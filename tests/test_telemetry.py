"""Synthetic Modbus reports through the production controller. No HA services."""
from datetime import timedelta
from types import SimpleNamespace
from unittest import IsolatedAsyncioTestCase
from unittest.mock import patch

import test_forecast_owner as fixtures
from sungrow_grid_pid.telemetry import EvidenceError, Telemetry

CHARGE = "number.battery_max_charge_power"
RESERVE = "number.battery_reserved_soc_for_backup"
BMS = "sensor.bms_max_charging_current"
DISCHARGE = "sensor.battery_max_discharge_power"
NORMAL = "scene.self_consumption_mode_max_battery_discharge"
DISCOUNT = "scene.self_consumption_mode_no_battery_discharge"
RESTORE = "automation.sungrow_self_consumption_mode_max_battery_discharge_scene_sets_rated_limit"


class TelemetryTests(IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        f = self.f = fixtures.TestForecastOwner()
        await f.asyncSetUp()
        self.t, self.m = t, m = f.t, f.m
        self.s = t.states
        self.now = t.now
        self.old = self.now - timedelta(hours=1)
        m.enabled = True
        saved = m.setting
        names = {"soc_entity": "sensor.battery_level", "reserve_soc_entity": RESERVE,
                 "charge_entity": CHARGE, "scene_entity": NORMAL, "discount_scene_entity": DISCOUNT}
        m.setting = lambda k: names.get(k) or saved(k)
        for key, n, unit in ((CHARGE, 24910, "W"), (RESERVE, 20, "%"), ("sensor.battery_level", 71.5, "%")):
            for entity in {key, key.replace("number.", "sensor.")}:
                self.s[entity] = SimpleNamespace(state=str(n), attributes={"unit_of_measurement":unit},
                    last_changed=self.old, last_updated=self.old, last_reported=self.old)
        self.s[CHARGE].attributes.update(min=10, max=25000, step=100)
        members = ["select.ems_mode", "select.battery_forced_charge_discharge"]
        for key, ids in ((NORMAL,members), (DISCOUNT,members+["number.battery_max_discharge_power"]), (RESTORE,[])):
            self.s[key] = SimpleNamespace(entity_id=key, state="on", attributes={"entity_id": ids}, last_reported=self.old)
        for state in self.s.values():
            state.last_reported = self.old
        m._telemetry.observe()
        for key, state in self.s.items():
            if key.startswith("sensor.") and key not in ("sensor.export_power","sensor.import_power"):
                state.last_reported = self.now
        t.planner.telemetry_contract = 1
        t.planner.sem_policy = lambda manager:dict(f.policy(manager), night_only=True)
        f.hold=False
        self.tel = m._telemetry

    async def test_stationary_templates_and_physical_poll(self):
        for key, unit, expected in [(RESERVE,"%",20),(CHARGE,"W",24910),("sensor.export_power","W",0)]:
            self.assertEqual(self.tel.value(key,unit,self.now,600), expected)
        await self.f.step()
        self.assertTrue(self.m.owner_display()["night_verified"])
        self.assertEqual(self.m.model_reason,"night")
        self.assertIsNone(self.m.model_target_w)
        self.assertFalse(self.t.calls)

    async def test_unknown_registration_mismatch_units_and_optimistic_state(self):
        physical=self.s["sensor.battery_max_charge_power"]
        for key in (CHARGE,"sensor.battery_max_charge_power"):
            registered=self.tel.registry.async_get
            with patch.object(self.tel.registry,"async_get",lambda k:None if k==key else registered(k)):
                with self.assertRaisesRegex(EvidenceError,"unverified"):
                    self.m._model_charge()
        with patch.object(physical,"state","22910"), self.assertRaisesRegex(EvidenceError,"mismatch"):
            self.m._model_charge()
        for state in (physical,self.s[CHARGE]):
            for bad in ("NaN","inf","unknown","unavailable",None):
                with patch.object(state,"state",bad), self.assertRaises(EvidenceError):
                    self.m._model_charge()
            for invalid in ({"restored":True},{"unit_of_measurement":"kW"}):
                with patch.dict(state.attributes,invalid), self.assertRaises(EvidenceError):
                    self.m._model_charge()
        self.assertFalse(self.t.calls)

    async def test_signed_meter_never_freshens_disagreement(self):
        self.s["sensor.export_power_raw"].state="-540"
        self.assertEqual(self.m._read("sensor.export_power","W",self.now,30),0)
        with self.assertRaisesRegex(EvidenceError,"mismatch"):
            self.m._read("sensor.import_power","W",self.now,15)
        self.s["sensor.import_power"].state="540"
        self.assertEqual(self.m._read("sensor.import_power","W",self.now,15),540)
        with patch.object(self.s["sensor.export_power_raw"],"last_reported",self.old):
            with self.assertRaises(EvidenceError):
                self.m._read("sensor.export_power","W",self.now,30)

    async def test_failed_poll_restart_and_duplicate_updates(self):
        for failure in ("unavailable","unknown"):
            self.s[BMS].state=failure
            await self.f.step()
            self.assertEqual(self.m.owner_display()["telemetry_problem"],"unavailable")
            self.s[BMS].state="40"
            await self.f.step()
            self.assertEqual(self.m.owner_display()["telemetry_problem"],"startup")
        self.m._telemetry = reboot = Telemetry(self.t.hass)
        reboot.registry = self.tel.registry
        self.s[BMS].last_reported=self.now+timedelta(milliseconds=1)
        later=self.now+timedelta(seconds=10)
        with self.assertRaisesRegex(EvidenceError,"startup"):
            reboot.value(BMS,"A",later,90)
        self.s[BMS].last_reported=later
        self.assertEqual(reboot.value(BMS,"A",later,90),40)
        reboot.observe()
        self.s[BMS].last_reported=self.now
        reboot.observe()
        with self.assertRaisesRegex(EvidenceError,"startup"):
            reboot.value(BMS,"A",later,90)
        self.assertFalse(self.t.calls)

    async def test_bms_age_boundary_slow_cycle_does_not_legitimize_actions(self):
        for age in (600,470,91,90,1,0):
            self.s[BMS].last_updated=self.now
            self.s[BMS].last_changed=self.old
            self.s[BMS].last_reported=self.now-timedelta(seconds=age)
            await self.f.step()
            status=self.m.owner_display()
            self.assertEqual(status["night_verified"],age<=90)
            if age>90:
                self.assertEqual(status["telemetry_issue"],"bms_charge")
                self.assertEqual(status["telemetry_limit"],90)
                self.assertEqual(status["telemetry_age"],age)
                self.assertIsNone(status["revision"])
        self.assertFalse(self.t.calls)
        self.assertTrue(self.m.import_enabled)

    async def test_no_day_or_sale_permission_from_night(self):
        self.f.change(**{CHARGE:25000,"sensor.battery_max_charge_power":25000})
        await self.f.step()
        self.assertTrue(self.m.owner_display()["night_verified"])
        for change in ({"export":True},{"morning":{"watts":5000}},{"night_only":False}):
            self.t.planner.sem_policy=lambda manager:dict({**self.f.policy(manager),"night_only":True},**change)
            await self.f.step()
            self.assertFalse(self.m.owner_display()["night_verified"])
            self.assertIsNone(self.m._lease)
        self.assertFalse(self.t.calls)

    async def test_absent_or_missing_plan_cant_start_fallback_after_delay(self):
        self.t.planner.sem_policy=lambda manager:None
        self.t.planner.control_reason="night"
        for peer in (True, False):
            if not peer:
                del self.t.hass.data["solar_yield_forecast"]
                self.m._had_master=False
                await self.m.resume_after_restore()
            for _ in range(3):
                await self.f.step()
                self.assertIsNone(self.m.started)
                self.assertFalse(await self.m._adjust_charge(CHARGE,24910,21910,0))
            self.assertFalse(self.t.calls)

    async def test_interrupted_delay_never_fires_a_baseline_step(self):
        self.m.params.update(delay=30,charge_gain=500)
        self.t.planner.sem_policy=lambda manager:None
        self.t.planner.control_reason="night"
        for sec in (0,12,28,61):
            self.t.now=self.now+timedelta(seconds=sec)
            for state in self.s.values():
                state.last_reported=self.t.now
            self.s[CHARGE].state="unavailable" if sec==28 else "24910"
            await self.f.step()
            self.assertFalse(self.t.calls)
            self.assertIsNone(self.m.started)
            self.assertEqual(self.m.status,"Grid Target: paused")

    async def test_no_journal_release_on_optimistic_stale_or_restart(self):
        self.m._model_journal=dict(entity_id=CHARGE,baseline=20910,previous=20910,command=24910)
        self.s["sensor.battery_max_charge_power"].last_reported=self.old
        self.s[CHARGE].last_reported=self.now
        await self.m.resume_after_restore()
        self.assertTrue(self.m._model_journal)
        self.s[CHARGE].state="20910"
        self.s["sensor.battery_max_charge_power"].last_reported=self.now
        self.assertFalse(await self.m._release_model("waiting"))
        self.assertTrue(self.m._model_journal)
        self.assertFalse(self.t.calls)

    async def test_scene_must_be_reversible_and_no_unowned_undo(self):
        self.f.hold=True
        for name in (NORMAL,DISCOUNT,RESTORE):
            with patch.object(self.s[name],"state","unknown"):
                await self.f.step()
                self.assertIsNone(self.m._night_owner)
        with patch.dict(self.s[DISCOUNT].attributes,entity_id=[CHARGE]):
            await self.f.step()
        self.f.limit(10)
        await self.f.step()
        await self.f.step(480)
        self.assertIsNone(self.m._night_owner)
        self.assertFalse(self.t.calls)

    async def test_readback_must_follow_scene_and_stale_samples_cant_cycle(self):
        self.f.hold=True
        self.s[DISCHARGE].last_reported=self.now-timedelta(seconds=3)
        async def scene(domain,service,data,blocking):
            self.t.calls.append(data["entity_id"])
            self.f.limit(10 if data["entity_id"]==DISCOUNT else 25000)
        self.t.hass.services.async_call=scene
        await self.f.step()
        await self.f.step()
        self.assertFalse(self.m.owner_display()["night_verified"])
        self.s[DISCHARGE].last_reported=self.now+timedelta(seconds=2)
        self.t.now=self.s[DISCHARGE].last_reported
        await self.f.step()
        self.assertTrue(self.m.owner_display()["night_verified"])
        self.assertEqual(self.t.calls,[DISCOUNT])
        self.t.now+=timedelta(minutes=20)
        for k,v in self.s.items():
            if k!=BMS:
                v.last_reported=self.t.now
        await self.f.step()
        self.assertFalse(self.m.owner_display()["night_verified"])
        self.assertIsNone(self.m._lease)
        self.assertEqual(self.t.calls,[DISCOUNT])
        await self.f.step(1)
        self.assertTrue(self.m.owner_display()["night_verified"])
        self.assertEqual(self.t.calls,[DISCOUNT])
        await self.f.step(480)
        self.assertEqual(self.t.calls,[DISCOUNT,NORMAL])
