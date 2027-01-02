"""Synthetic first-party HA states only. No live services or scenes."""
from datetime import datetime, time, timedelta
from types import SimpleNamespace
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, patch
from zoneinfo import ZoneInfo

import test_model_control as fixtures


def install_readings(t):
    from sungrow_grid_pid.telemetry import IDs
    values={
        "sensor.export_power_raw":(0,"W"),
        "sensor.export_power":(0,"W"), "sensor.import_power":(0,"W"),
        "sensor.battery_temperature":(23,"°C"),"sensor.battery_voltage":(500,"V"),
        "sensor.bms_max_charging_current":(65,"A"),"sensor.bms_max_discharging_current":(54,"A"),
        "sensor.ems_mode_selection_raw":(0,None),"sensor.battery_forced_charge_discharge_cmd_raw":(204,None),
        "sensor.export_power_limit":(14000,"W"),"number.export_power_limit":(14000,"W"),
        "switch.export_power_limit":("on",None),"scene.discount":("available",None),
        "sensor.battery_max_discharge_power":(25000,"W"),"number.battery_max_discharge_power":(25000,"W"),
        "number.forced_power":(8000,"W"),"sensor.battery_forced_charge_discharge_power":(8000,"W"),
        "sensor.total_battery_charge_from_pv":(500,"kWh"),"sensor.total_battery_charge":(500,"kWh"),
        "sensor.battery_min_soc":(70,"%"),
    }
    for key,(val,unit) in values.items():
        t.states[key]=SimpleNamespace(state=str(val),attributes={"unit_of_measurement":unit},last_reported=t.now)
    t.states["number.battery_max_discharge_power"].attributes.update(min=10,max=25000,step=100)
    t.m._telemetry.registry=SimpleNamespace(async_get=lambda key:SimpleNamespace(
        platform=IDs[key][0],unique_id=IDs[key][1],disabled_by=None) if key in IDs else None)
    for state in t.states.values():
        state.last_reported=t.now-timedelta(seconds=5)
    t.m._telemetry.observe()
    for state in t.states.values():
        state.last_reported=t.now
    saved=t.m.setting
    mapping={"export_entity":"sensor.export_power","discount_scene_entity":"scene.discount"}
    t.m.setting=lambda k:mapping.get(k) or saved(k)


class TestForecastOwner(IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        t=self.t=fixtures.ModelControlTests()
        await t.asyncSetUp()
        self.m=m=t.m
        t.now=datetime(2026,12,31,23,1,tzinfo=ZoneInfo("Asia/Jerusalem"))
        install_readings(t)
        m.start_time=time(7,30)
        m.tariff_start=time(23,1)
        m.tariff_end=time(6,59)
        m.enabled=m.tariff_enabled=m.morning_enabled=False
        m.model_enabled=m.import_enabled=True
        m.params["import_delay"]=0
        self.hold=True
        self.morning=False
        self.broken=False
        self.missing=False
        self.fail=False
        t.planner.master_contract=1
        t.planner.sem_policy=self.policy
        t.hass.services.async_call=self.write

    def policy(self, manager):
        if self.missing:
            return None
        now=self.t.now
        at=now.timestamp()
        window=manager._window_id(now)
        sale=dict(id=now.date().isoformat(),start=at,end=at+150,stop_pct=70,energy_dc=.6,watts=8000)
        return dict(schema=1,source="syf",revision="b"*32,issued=at,checked=at,expires=at+900,
                    soc=71.5,reserve=20,floor=20,capacity=40,permitted_w=14000,window=window,
                    night=bool(window and self.hold),export=False,morning=sale if self.morning else None)

    def change(self, **values):
        for key,value in values.items():
            self.t.states[key].state=str(value)
            if key in ("sensor.import_power","sensor.export_power"):
                self.t.states["sensor.export_power_raw"].state=str(-value if key=="sensor.import_power" else value)

    def limit(self, n):
        self.change(**{"sensor.battery_max_discharge_power":n,"number.battery_max_discharge_power":n})

    async def write(self,domain,service,data,blocking):
        entity=data["entity_id"]
        self.t.calls.append(entity)
        if domain=="number":
            self.assertEqual(entity,"number.battery_max_discharge_power")
            self.limit(data["value"])
            return
        self.assertEqual((domain,service),("scene","turn_on"))
        if self.fail:
            raise TimeoutError
        if not self.broken:
            force=entity=="scene.forced"
            self.change(**{"sensor.ems_mode_selection_raw":2 if force else 0,
                           "sensor.battery_forced_charge_discharge_cmd_raw":187 if force else 204})
            self.limit(10 if entity=="scene.discount" else 25000)

    async def step(self,minutes=0):
        if minutes:
            self.t.now+=timedelta(minutes=minutes)
            self.m.import_settle_until=self.m._scene_retry=self.m._scene_until=0
            for state in self.t.states.values():
                state.last_reported=self.t.now
        await self.m.tick(None)

    async def restart(self):
        prior=self.t.hass.persisted[fixtures.STORE_KEY]
        self.m._init_owner(prior)
        await self.m.resume_after_restore()

    async def test_overnight_identity_no_duplicate_and_off_restores_manual(self):
        await self.step(-2)
        self.assertFalse(self.t.calls)
        await self.step(2)
        await self.step()
        self.assertEqual(self.t.calls,["scene.discount"])
        self.assertTrue(self.m.effective_night)
        self.assertFalse(self.m.tariff_enabled)
        self.assertEqual(self.m._window_seen,"2026-12-31/1381/0419")
        await self.step(59)
        await self.restart()
        self.missing=True
        await self.step()
        self.missing=False
        await self.step()
        self.assertEqual(self.m._window_seen,"2026-12-31/1381/0419")
        self.assertEqual(self.t.calls,["scene.discount"])
        await self.step(418)
        self.assertTrue(self.m.effective_night)
        await self.step(1)
        await self.step(1)
        self.assertEqual(self.t.calls,["scene.discount","scene.self"])
        self.assertFalse(self.m.effective_night)
        await self.step(961)
        self.assertIsNone(self.m._window_id(self.t.now))
        self.assertEqual(len(self.t.calls),2)
        await self.m.set_model(False)
        self.assertFalse(self.m.effective_grid)
        self.assertTrue(self.m.import_enabled)
        self.assertFalse(self.m.morning_enabled)

    async def test_counter_to_manual_intent_and_no_command_on_equal_state(self):
        self.hold=False
        self.m.tariff_enabled=self.m.morning_enabled=True
        self.m._tariff_applied_mode="discount"
        self.limit(10)
        await self.step()
        await self.step(1)
        self.assertFalse(self.m.effective_night)
        self.assertEqual(self.t.calls,["scene.self"])
        await self.m.set_model(False)
        await self.step(1)
        self.assertEqual(self.t.calls,["scene.self","scene.discount"])
        self.assertTrue(self.m.tariff_enabled and self.m.morning_enabled and self.m.import_enabled)

    async def test_external_limit_ends_ownership_without_overwrite(self):
        await self.step()
        await self.step(1)
        self.limit(25000)
        await self.step(1)
        self.assertFalse(self.m.model_enabled)
        self.assertEqual(self.t.calls,["scene.discount"])

    async def test_unconfirmed_and_ambiguous_scene_dont_compete_with_import(self):
        self.fail=True
        self.hold=False
        self.m.tariff_enabled=True
        self.m._tariff_applied_mode="discount"
        self.limit(10)
        self.change(**{"sensor.import_power":20000})
        await self.step()
        await self.step()
        self.assertEqual(self.t.calls,["scene.self"])
        self.assertTrue(self.m.import_enabled)
        self.m._scene_until=self.m.import_settle_until=0
        self.t.states["sensor.import_power"].last_reported=datetime.now(self.t.now.tzinfo)
        await self.step()
        self.assertEqual(self.t.calls,["scene.self","number.battery_max_discharge_power"])
        await self.step()
        self.assertEqual(len(self.t.calls),2)
        self.assertTrue(self.m.import_enabled)
        self.assertEqual(self.m.import_baseline,10)

    async def test_missing_or_invalid_blocks_but_stationary_inputs_allow_scene(self):
        for key,bad in [("sensor.battery_temperature","unavailable"),("sensor.bms_max_charging_current",0),
                        ("number.reserve",21),("sensor.soc","nan"),("sensor.battery_voltage",-1),
                        ("sensor.bms_max_discharging_current",0),("sensor.export_power_limit",15000),
                        ("sensor.ems_mode_selection_raw",2),("sensor.battery_max_discharge_power",12000)]:
            with patch.object(self.t.states[key],"state",str(bad)):
                await self.step()
                self.assertFalse(self.t.calls,key)
        charge=self.t.states["number.charge"]
        with patch.object(charge,"state","25000"),patch.dict(charge.attributes,step=100):
            await self.step()
            self.assertEqual(self.m._policy_reason,"restore_unverified")
        self.assertFalse(self.t.calls)
        with patch.object(self.t.states["sensor.battery_voltage"],"last_reported",self.t.now-timedelta(seconds=95)):
            await self.step()
        self.assertEqual(self.t.calls,["scene.discount"])

    async def test_morning_once_physical_stop_and_restart(self):
        self.morning=True
        self.m.morning_enabled=True
        await self.step(509)
        self.assertEqual(self.t.calls,["scene.forced"])
        await self.step()
        self.assertTrue(self.m.owner_display()["confirmed"])
        self.assertTrue(self.m.owner_display()["outputs"]["morning"])
        self.assertEqual(self.m.owner_display()["outputs_until"],self.m._morning_owner["end"])
        await self.restart()
        await self.step()
        self.assertEqual(self.t.calls,["scene.forced","scene.self"])
        self.m._scene_until=self.m._scene_retry=0
        await self.step()
        await self.step()
        await self.m.set_model(False)
        await self.step()
        self.assertEqual(self.t.calls,["scene.forced","scene.self"])
        self.assertTrue(self.m.morning_enabled)

    async def test_slow_current_limits_still_constrain_both_power_paths(self):
        self.morning=True
        self.t.now+=timedelta(minutes=509)
        for key, state in self.t.states.items():
            if key.startswith("sensor.bms_max_"):
                state.last_reported=self.t.now-timedelta(seconds=600)
                state.state="5"
            else:
                state.last_reported=self.t.now
        await self.step()
        self.assertEqual(self.m._policy_reason,"verified")
        self.assertEqual(self.m._bms["discharge_w"],2500)
        self.assertEqual(self.m._bms["charge_w"],2500)
        self.assertIsNone(self.m._morning_owner)
        self.assertFalse(self.t.calls)
        self.m._lease.update(export=True,morning=None)
        self.m.model_target_w=10000
        entity=self.m.setting("charge_entity")
        current=self.m._model_charge()
        self.assertTrue(self.m._restorable(entity,current))
        self.assertFalse(await self.m._adjust_charge(entity,current,3000,5000))
        self.assertIsNone(self.m._model_journal)
        self.assertFalse(self.t.calls)

    async def test_sale_needs_pv_physical_floor_power_and_freshness(self):
        self.morning=True
        self.t.now+=timedelta(minutes=509)
        for v in self.t.states.values():
            v.last_reported=self.t.now
        for key,bad in [("sensor.total_battery_charge_from_pv",499),("sensor.battery_min_soc",0),
                        ("sensor.battery_forced_charge_discharge_power",8100),
                        ("sensor.bms_max_discharging_current",5),("sensor.export_power",10000),
                        ("sensor.import_power",20000),("sensor.battery_temperature",60)]:
            with patch.object(self.t.states[key],"state",str(bad)):
                await self.step()
                self.assertFalse(self.t.calls,key)
        async def race():
            self.change(**{"number.reserve":28})
        with patch.object(self.m,"persist",side_effect=race):
            await self.step()
        self.assertFalse(self.t.calls)

    async def test_check_in_flight_never_opens_a_new_window_or_extends_a_plan(self):
        now=self.t.now.timestamp()
        p=self.policy(self.m)
        p.update(checked=now-3599,expires=now+31)
        self.t.planner.weather_hold_seconds=30
        self.t.planner.sem_policy=lambda m:dict(p)
        await self.step()
        await self.step()
        self.assertTrue(self.m.effective_night)
        self.m._scene_until=0
        self.t.now+=timedelta(seconds=1)
        p.update(checking=True)
        await self.step()
        self.assertEqual(self.m._policy_reason,"verified")
        self.assertEqual(self.m._lease["checked"],now-3599)
        self.m._lease=None
        self.assertIsNone(self.m._policy(self.t.now)[1])
        self.t.now+=timedelta(seconds=30)
        self.assertIsNone(self.m._policy(self.t.now)[1])
        self.assertEqual(self.t.calls,["scene.discount"])

    async def test_model_switch_cannot_enable_paired_peer(self):
        await self.m.set_model(False)
        switch=fixtures.switch_module.ModelSwitch(self.m)
        switch._context=SimpleNamespace(user_id="admin")
        switch.hass=self.t.hass
        switch.hass.auth=SimpleNamespace(async_get_user=AsyncMock(return_value=SimpleNamespace(is_admin=True)))
        exceptions=SimpleNamespace(HomeAssistantError=ValueError)
        with patch.dict("sys.modules",{"homeassistant.exceptions":exceptions}), self.assertRaisesRegex(ValueError,"Solar Yield Forecast"):
            await switch.async_turn_on()
        self.assertFalse(self.m.model_enabled)
