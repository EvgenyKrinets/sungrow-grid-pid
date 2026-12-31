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
BMS_OUT = "sensor.bms_max_discharging_current"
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
        for key, issue in ((BMS, "bms_charge"), (BMS_OUT, "bms_discharge")):
            for age in (1201, 1200, 1199, 601, 600, 91, 0):
                with self.subTest(key=key, age=age):
                    self.s[key].last_reported=self.old
                    self.tel.observe()
                    self.s[key].last_updated=self.now
                    self.s[key].last_changed=self.old
                    self.s[key].last_reported=self.now-timedelta(seconds=age)
                    await self.f.step()
                    status=self.m.owner_display()
                    self.assertEqual(status["night_verified"],age<=1200)
                    self.assertEqual(status["bms_limit"],1200)
                    if age>1200:
                        self.assertEqual(status["telemetry_issue"],issue)
                        self.assertEqual(status["telemetry_limit"],1200)
                        self.assertEqual(status["telemetry_age"],age)
                        self.assertIsNone(status["revision"])
                        self.assertEqual(status["outputs"],dict(grid=None,night=None,morning=None))
        self.assertFalse(self.t.calls)
        self.assertTrue(self.m.import_enabled)

    async def test_slow_limit_only_for_known_current_channels(self):
        for key in (BMS,BMS_OUT):
            self.s[key].last_reported=self.now-timedelta(seconds=1199)
        await self.f.step()
        self.assertTrue(self.m.owner_display()["night_verified"])
        for key, limit in (("sensor.battery_voltage",90),(DISCHARGE,90),
                           ("sensor.battery_temperature",600),("sensor.battery_level",600),
                           ("sensor.battery_reserved_soc_for_backup",600),
                           ("sensor.ems_mode_selection_raw",30)):
            with self.subTest(key=key):
                self.s[key].last_reported=self.now-timedelta(seconds=limit+1)
                await self.f.step()
                status=self.m.owner_display()
                self.assertFalse(status["night_verified"])
                self.assertEqual(status["telemetry_limit"],limit)
                self.s[key].last_reported=self.now
                await self.f.step()
        self.assertFalse(self.t.calls)

    async def test_slow_sources_do_not_allow_wrong_registry_or_units(self):
        get=self.tel.registry.async_get
        for key in (BMS,BMS_OUT):
            self.s[key].last_reported=self.now-timedelta(seconds=601)
            for field,bad in (("platform","template"),("unique_id","other"),("disabled_by","user")):
                fake=get(key)
                setattr(fake,field,bad)
                with patch.object(self.tel.registry,"async_get",lambda k:fake if k==key else get(k)):
                    await self.f.step()
                    self.assertEqual(self.m.owner_display()["telemetry_problem"],"unverified")
            for bad in ("0","-1","nan","inf","1001",True):
                with patch.object(self.s[key],"state",bad):
                    await self.f.step()
                    self.assertFalse(self.m.owner_display()["night_verified"])
            with patch.dict(self.s[key].attributes,unit_of_measurement="mA"):
                await self.f.step()
                self.assertFalse(self.m.owner_display()["night_verified"])
        self.assertFalse(self.t.calls)

    async def test_missing_report_and_explicit_failure_are_distinct_across_midnight(self):
        self.f.hold=True
        self.m.tariff_enabled=True
        self.f.limit(10)
        self.m._tariff_applied_mode="discount"
        begin=self.now.replace(hour=23,minute=50)
        for age in (0,600,1199,1200,1201):
            self.t.now=begin+timedelta(seconds=age)
            for key,state in self.s.items():
                state.last_reported=begin if key in (BMS,BMS_OUT) else self.t.now
            await self.f.step()
            status=self.m.owner_display()
            if age<=1200:
                self.assertTrue(status["night_verified"])
                self.assertEqual(status["night_window"],"2026-12-31/1381/0419")
                self.assertEqual(status["outputs"],dict(grid=False,night=True,morning=False))
            else:
                self.assertEqual(status["telemetry_problem"],"stale")
                self.assertFalse(status["night_verified"])
        self.s[BMS].last_reported=self.s[BMS_OUT].last_reported=self.t.now
        await self.f.step()
        self.assertTrue(self.m.owner_display()["night_verified"])
        for state,extra in (("unknown",{}),("unavailable",{}),("20",{"restored":True})):
            with patch.object(self.s[BMS_OUT],"state",state),patch.dict(self.s[BMS_OUT].attributes,extra):
                await self.f.step()
                self.assertFalse(self.m.owner_display()["night_verified"])
                self.assertEqual(self.m.owner_display()["telemetry_problem"],"unavailable")
            await self.f.step()
            self.assertEqual(self.m.owner_display()["telemetry_problem"],"startup")
            await self.f.step(10)
            self.assertTrue(self.m.owner_display()["night_verified"])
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

    async def test_restart_inside_manual_discount_does_not_repeat_the_scene(self):
        self.f.hold=True
        self.m.tariff_enabled=True
        self.f.limit(10)
        self.t.now=self.now+timedelta(hours=2)
        self.s[NORMAL].state=self.old.isoformat()
        self.s[DISCOUNT].state=(self.now+timedelta(minutes=5)).isoformat()
        self.m._tariff_applied_mode=None
        self.m._had_master=True
        self.m._telemetry=Telemetry(self.t.hass)
        self.m._telemetry.registry=self.tel.registry
        await self.m.resume_after_restore()
        await self.f.step()
        self.assertFalse(self.t.calls)
        self.assertFalse(self.m.owner_display()["night_verified"])
        await self.f.step(1)
        self.assertTrue(self.m.owner_display()["night_verified"])
        self.assertEqual(self.m._tariff_applied_mode,"discount")
        self.assertIsNone(self.m._night_owner)
        self.assertTrue(self.m.tariff_enabled)
        await self.m.set_model(False)
        self.assertTrue(self.m.tariff_enabled)
        self.assertFalse(self.t.calls)

    async def test_no_manual_replay_while_paired_without_plan_or_during_withdrawal(self):
        self.m.tariff_enabled=True
        self.f.limit(10)
        self.m._tariff_applied_mode=None
        self.s[NORMAL].state=self.old.isoformat()
        self.s[DISCOUNT].state=self.now.isoformat()
        policy=self.t.planner.sem_policy
        self.t.planner.sem_policy=lambda manager:None
        for reason in ("no_plan","weather","night","binding","target","cached","tariff"):
            self.t.planner.control_reason=reason
            await self.f.step(1)
            self.assertFalse(self.t.calls,reason)
            self.assertFalse(self.m.owner_display()["night_verified"])
        self.f.hold=True
        self.t.planner.sem_policy=policy
        await self.f.step(1)
        self.assertTrue(self.m.owner_display()["night_verified"])
        self.assertFalse(self.t.calls)
        self.t.planner.sem_policy=lambda manager:None
        await self.f.step(1)
        self.assertFalse(self.m.owner_display()["night_verified"])
        self.assertFalse(self.t.calls)
        self.assertTrue(self.m.import_enabled)
        self.assertTrue(self.m.tariff_enabled)

    async def test_later_normal_scene_prevents_adopting_a_low_external_limit(self):
        self.m.tariff_enabled=True
        self.f.limit(10)
        self.s[DISCOUNT].state=self.now.isoformat()
        self.s[NORMAL].state=(self.now+timedelta(minutes=1)).isoformat()
        await self.f.step(2)
        self.assertFalse(self.t.calls)
        self.assertFalse(self.m.owner_display()["night_verified"])
        self.assertIsNone(self.m._night_owner)
        self.assertIsNone(self.m._tariff_applied_mode)

    async def test_observed_scene_proof_must_remain_current_until_dispatch(self):
        self.m.tariff_enabled=True
        self.f.limit(10)
        self.s[DISCOUNT].state=self.now.isoformat()
        self.s[NORMAL].state=self.old.isoformat()
        self.f.hold=True
        await self.f.step(1)
        self.assertTrue(self.m.owner_display()["night_verified"])
        self.s[NORMAL].state=self.t.now.isoformat()
        await self.f.step(1)
        self.assertFalse(self.m.owner_display()["night_verified"])
        self.f.hold=False
        await self.f.step()
        self.assertFalse(self.t.calls)
        self.s[DISCOUNT].state=self.t.now.isoformat()
        async def external_switch():
            self.s[NORMAL].state=self.t.now.isoformat()
        with patch.object(self.m,"persist",side_effect=external_switch):
            await self.f.step(1)
        await self.f.step()
        self.assertFalse(self.m.owner_display()["night_verified"])
        self.assertFalse(self.t.calls)
        self.assertIsNone(self.m._night_owner)

    async def test_manual_discount_after_restart_closes_once_with_fresh_policy(self):
        self.m.tariff_enabled=True
        self.f.limit(10)
        self.s[NORMAL].state=self.old.isoformat()
        self.s[DISCOUNT].state=self.now.isoformat()
        self.f.hold=True
        await self.f.step(1)
        self.assertTrue(self.m.owner_display()["night_verified"])
        await self.f.step(476)
        self.assertTrue(self.m.owner_display()["outputs"]["night"])
        self.assertFalse(self.t.calls)
        policy=self.t.planner.sem_policy
        self.t.planner.sem_policy=lambda manager:None
        await self.f.step(1)
        self.assertFalse(self.m.owner_display()["night_verified"])
        self.assertFalse(self.t.calls)
        self.t.planner.sem_policy=policy
        await self.f.step()
        self.assertEqual(self.t.calls,[NORMAL])
        self.f.limit(25000)
        await self.f.step(1)
        await self.f.step(1)
        self.assertFalse(self.m.owner_display()["outputs"]["night"])
        self.assertEqual(self.t.calls,[NORMAL])
        self.assertTrue(self.m.import_enabled)

    async def test_observed_manual_scene_needs_new_physical_results(self):
        self.m.tariff_enabled=True
        self.f.limit(10)
        self.f.hold=True
        self.s[NORMAL].state=self.old.isoformat()
        self.s[DISCOUNT].state=self.now.isoformat()
        for key in (DISCHARGE,"sensor.ems_mode_selection_raw","sensor.battery_forced_charge_discharge_cmd_raw"):
            with patch.object(self.s[key],"last_reported",self.now-timedelta(seconds=2)):
                await self.f.step()
                self.assertFalse(self.m.owner_display()["night_verified"])
        await self.f.step(1)
        self.assertTrue(self.m.owner_display()["night_verified"])
        self.assertFalse(self.t.calls)

    async def test_old_observation_cannot_confirm_a_later_supplier_window(self):
        self.m.tariff_enabled=True
        self.f.limit(10)
        self.s[DISCOUNT].state=self.now.isoformat()
        self.s[NORMAL].state=self.old.isoformat()
        self.f.hold=True
        await self.f.step(1)
        self.assertTrue(self.m.owner_display()["night_verified"])
        await self.f.step(3*1440)
        self.assertFalse(self.m.owner_display()["night_verified"])
        self.assertFalse(self.t.calls)

    async def test_no_assumption_of_ownership_from_low_value_only(self):
        self.f.hold=True
        self.m.tariff_enabled=True
        self.f.limit(10)
        self.m._tariff_applied_mode=None
        self.s[DISCOUNT].state=(self.now-timedelta(days=1)).isoformat()
        await self.f.step()
        self.assertFalse(self.m.owner_display()["night_verified"])
        self.assertIsNone(self.m._night_owner)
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
