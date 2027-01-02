"""Exercise the install, options and telemetry bindings without device services."""
from importlib import import_module
import json
from pathlib import Path
import sys
from types import SimpleNamespace as NS
import unittest
from unittest.mock import patch

from test_restart_restore import FakeHass, FakeState, FakeEntry, manager_module
from sungrow_grid_pid.telemetry import IDs, INPUTS, Telemetry, EvidenceError, invalid_sources


class Flow:
    def __init_subclass__(cls, **kwargs):
        pass

    def _async_current_entries(self):
        return []

    def async_show_form(self, **kwargs):
        return kwargs

    def async_create_entry(self, **kwargs):
        return kwargs


class Setup(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.hass = FakeHass()
        self.states = self.hass.states.values
        self.registry = NS(async_get_entity_id=lambda *args: None, async_get=lambda key: None)
        self.states.update({
            "sensor.battery_voltage": FakeState(600, {"unit_of_measurement": "V"}),
            "sensor.battery_level": FakeState(67, {"unit_of_measurement": "%"}),
            "sensor.storage_charge": FakeState(0, {"unit_of_measurement": "kW"}),
            "sensor.other_voltage": FakeState(620, {"unit_of_measurement": "V"}),
        })
        # Keep SEM tests dependency-free in both release and PR validation.
        def marker(key, **kwargs):
            return key, kwargs.get("default"), kwargs.get("description", {}).get("suggested_value")
        vol = NS(Required=marker, Optional=marker, Schema=lambda fields: fields)
        selectors = NS(EntitySelector=lambda v:v, EntitySelectorConfig=NS,
                       NumberSelector=lambda v:v, NumberSelectorConfig=NS)
        import homeassistant, homeassistant.helpers
        with patch.dict(sys.modules, {"voluptuous":vol}), patch.object(
            homeassistant, "config_entries", NS(ConfigFlow=Flow, OptionsFlow=Flow), create=True
        ), patch.object(sys.modules["homeassistant.helpers"], "selector", selectors, create=True), patch.object(
            sys.modules["homeassistant.helpers"], "entity_registry", NS(async_get=lambda h:self.registry), create=True
        ):
            self.module = import_module("sungrow_grid_pid.config_flow")

    async def test_clean_install_and_custom_read_only_feedback(self):
        flow = self.module.SungrowGridPidConfigFlow()
        flow.hass = self.hass
        fields = (await flow.async_step_user())["data_schema"]
        self.assertIn(("ramp_w_min",200,None), fields)
        self.assertIn(("soc_entity",None,"sensor.battery_level"), fields)
        form = await flow.async_step_user(dict(FakeEntry.data, configure_sources=True))
        self.assertEqual(form["step_id"], "sources")
        self.assertEqual({key[0] for key in form["data_schema"]}, set(INPUTS))
        self.assertIn(("battery_voltage",None,"sensor.battery_voltage"), form["data_schema"])
        entry = await flow.async_step_sources(dict(battery_charging_power="sensor.storage_charge"))
        self.assertEqual(entry["data"]["battery_charging_power"], "sensor.storage_charge")
        self.assertNotIn("configure_sources", entry["data"])
        self.assertFalse(self.hass.services.calls)

    async def test_upgrade_preserves_explicit_values_and_clears_optional_binding(self):
        flow = self.module.SungrowGridPidOptionsFlow()
        flow.hass = self.hass
        flow.config_entry = NS(data=FakeEntry.data,options={"ramp_w_min": 300,
            "battery_voltage": "sensor.other_voltage", "legacy_option": 42})
        form = await flow.async_step_init()
        self.assertIn(("ramp_w_min",300,None), form["data_schema"])
        new = dict(FakeEntry.data)
        del new["soc_entity"]
        updated = (await flow.async_step_init(new))["data"]
        self.assertEqual(updated["soc_entity"], "")
        self.assertEqual(updated["legacy_option"],42)
        self.assertEqual(updated["battery_voltage"], "sensor.other_voltage")
        self.assertEqual(updated["ramp_w_min"],300)
        self.assertFalse(self.hass.services.calls)

    async def test_aliases_and_physical_verification(self):
        tel = Telemetry(self.hass)
        tel.registry = self.registry
        self.registry.async_get_entity_id = lambda domain,platform,uid: (
            "sensor.other_voltage" if uid=="sg_battery_voltage" else None)
        self.registry.async_get = lambda key: NS(platform="modbus",unique_id="sg_battery_voltage",
                                                 disabled_by=None)
        self.assertEqual(tel.value("sensor.battery_voltage","V",None,None),620)
        self.registry.async_get = lambda key: NS(platform="template",unique_id="wrong",disabled_by=None)
        with self.assertRaises(EvidenceError):
            tel.value("sensor.battery_voltage","V",None,None)
        tel.options.update(battery_voltage="sensor.other_voltage")
        self.assertEqual(tel.value("sensor.battery_voltage","V",None,None),620)
        self.states["sensor.other_voltage"].state="unavailable"
        with self.assertRaises(EvidenceError):
            tel.value("sensor.battery_voltage","V",None,None)
        self.assertFalse(self.hass.services.calls)

    async def test_wrong_units_duplicate_inputs_and_bad_rate(self):
        errors=invalid_sources(self.hass.states,dict(battery_voltage="sensor.storage_charge",
            battery_temperature="sensor.other_voltage", bms_max_charging_current="sensor.storage_charge",
            export_power_raw="sensor.missing"))
        self.assertEqual(errors["battery_temperature"],"wrong_unit")
        self.assertEqual(errors["battery_voltage"],"duplicate_source")
        self.assertEqual(errors["export_power_raw"],"entity_not_found")
        for rate in (-1, 99, True, float("nan"), 3000):
            self.assertIn("ramp_w_min", self.module.verify(self.hass,dict(FakeEntry.data,ramp_w_min=rate)))

    async def test_default_sensor_source_for_legacy_entry_with_no_soc_selection(self):
        entry=NS(entry_id="example",options={},data={k:v for k,v in FakeEntry.data.items() if k!="soc_entity"})
        manager=manager_module.EnergyManager(self.hass, entry)
        self.assertFalse(manager.setting("soc_entity"))
        manager._telemetry.registry=NS(async_get=lambda k:NS(
            platform=IDs[k][0],unique_id=IDs[k][1],disabled_by=None))
        self.assertEqual(manager.setting("soc_entity"),"sensor.battery_level")
        entry.options["soc_entity"]=""
        self.assertFalse(manager.setting("soc_entity"))
        self.assertFalse(manager.model_enabled)
        self.assertFalse(self.hass.services.calls)

    def test_translated_picker_coverage(self):
        path=Path(self.module.__file__).parent
        for file in [path/"strings.json", *(path/"translations").glob("*.json")]:
            catalog=json.loads(file.read_text(encoding="utf-8"))
            for section,root in (("config","user"), ("options","init")):
                steps=catalog[section]["step"]
                self.assertEqual(set(steps["sources"]["data"]),set(INPUTS))
                self.assertTrue(steps[root]["data_description"]["configure_sources"])
                self.assertTrue(steps[root]["data_description"]["ramp_w_min"])

    async def test_explicit_renamed_grid_needs_matching_independent_raw(self):
        self.registry.async_get = lambda key: NS(platform="external", unique_id=key, disabled_by=None)
        self.states["sensor.signed"] = FakeState(4200, {"unit_of_measurement": "W"})
        self.states["sensor.export"] = FakeState(4200, {"unit_of_measurement": "W"})
        flow = self.module.SungrowGridPidConfigFlow()
        flow.hass = self.hass
        await flow.async_step_user(dict(FakeEntry.data, configure_sources=True))
        entry = await flow.async_step_sources(dict(export_power_raw="sensor.signed"))
        tel = Telemetry(self.hass, entry["data"])
        tel.registry = self.registry
        self.assertEqual(tel.source_id("sensor.export_power"), "sensor.export")
        self.assertEqual(tel.value("sensor.export", "W", None, None), 4200)
        self.states["sensor.signed"].state = "4201"
        with self.assertRaises(EvidenceError):
            tel.value("sensor.export", "W", None, None)
        self.assertFalse(self.hass.services.calls)
