"""Synthetic Forecast/SEM interaction through production ticks and paired readbacks."""
from datetime import timedelta
from unittest import IsolatedAsyncioTestCase
from unittest.mock import patch

import test_telemetry as fixtures
from test_model_control import switch_module

CHARGE = fixtures.CHARGE
PHYSICAL = "sensor.battery_max_charge_power"


class SurplusTests(IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        setup = fixtures.TelemetryTests()
        await setup.asyncSetUp()
        self.f, self.m, self.t, self.s = setup.f, setup.m, setup.t, setup.s
        self.t.now = self.t.now.replace(hour=12, minute=0)
        self.m.params.update(export_target=15000, dead_band=1000, charge_gain=1000, delay=1)
        self.m.enabled = False  # Manual switch and higher manual target stay saved.
        self.m.morning_enabled = True
        self.t.planner.weather_contract = 2
        self.t.planner.surplus_contract = 1
        self.t.planner.sem_policy = lambda manager: dict(
            self.f.policy(manager), export=True, soc=float(self.s["sensor.battery_level"].state)
        )
        stamp = self.t.now.timestamp()
        self.plan = self.t.plan = dict(
            version=2, mode="fresh", source="syf", date=self.t.now.date().isoformat(),
            issued_at=stamp, checked_at=stamp, expires_at=stamp+900, revision="a"*32,
            target_w=13000, baseline_w=15000, authorized_w=14000,
            adaptive=1, objective="surplus", reserve_pct=20, soc_pct=71.5, gain=-.3,
            day=dict(sell=False, morning_slots=[], grid_kwh=0., morning_kwh=0.,
                     charge_hint_w=0, hold=False),
        )
        for state in self.s.values():
            state.last_reported = None

        async def write(domain, service, data, blocking):
            self.assertEqual((domain, service, data["entity_id"]), ("number", "set_value", CHARGE))
            self.t.calls.append(data["value"])
            self.charge(data["value"])

        self.t.hass.services.async_call = write

    def charge(self, watts):
        self.f.change(**{CHARGE: watts, PHYSICAL: watts})

    def export(self, watts):
        self.f.change(**{"sensor.export_power": watts})

    async def tick(self, seconds=1):
        self.t.now += timedelta(seconds=seconds)
        await self.f.step()

    async def test_signed_gain_adaptive_updates_and_manual_restore(self):
        self.m.params["delay"] = 30
        await self.tick()
        attrs = switch_module.ModelSwitch(self.m).extra_state_attributes
        self.assertEqual((attrs["target_w"], attrs["gain"]), (13000, -.3))
        self.assertTrue(attrs["display"]["dispatch"]["outputs"]["grid"])
        self.assertEqual(attrs["display"]["base_w"], 15000)
        self.plan.update(target_w=4000, gain=0, revision="c"*32)
        await self.tick(15)
        self.assertEqual(self.m.model_target_w, 4000)
        self.assertFalse(self.t.calls)
        await self.tick(15)
        self.assertEqual(self.t.calls, [24810])
        await self.m.set_model(False)
        self.assertEqual(self.t.calls, [24810, 24910])
        self.assertFalse(self.m.enabled)
        self.assertTrue(self.m.morning_enabled)
        self.assertEqual(self.m.params["export_target"], 15000)
        self.assertIsNone(self.m.model_target_w)
        self.assertIsNone(self.m._model_journal)

    async def test_contract_does_not_allow_bad_data_or_export_above_cap(self):
        await self.tick(30)
        self.assertEqual(self.m.model_status, "active")
        for change in (dict(objective="other"), dict(adaptive=0), dict(gain=float("nan")),
                       dict(target_w=14100), dict(target_w=3050), dict(target_w=-100),
                       dict(baseline_w=14000), dict(authorized_w=16000), dict(expires_at=0)):
            with self.subTest(change=change), patch.dict(self.plan, change):
                self.assertEqual(self.m._model_input()[0], "invalid_plan")
        for hint in (-1, True, 320.5, float("inf")):
            with patch.dict(self.plan["day"], charge_hint_w=hint):
                self.assertEqual(self.m._model_input()[0], "invalid_plan")
        with patch.object(self.t.planner, "surplus_contract", None):
            self.assertNotEqual(self.m._model_input()[0], "active")
        self.assertFalse(self.t.calls)

    async def test_low_export_and_zero_target_with_nonzero_band(self):
        self.charge(10)
        self.export(400)
        self.plan.update(target_w=0)
        await self.tick(30)
        await self.tick(30)
        self.assertEqual(self.t.calls, [110])
        self.plan.update(target_w=100)
        self.export(0)
        await self.tick(30)
        await self.tick(30)
        self.assertEqual(self.t.calls, [110, 10])
        self.export(500)
        await self.tick(30)
        await self.tick(30)
        self.assertEqual(self.t.calls, [110, 10, 110])

    async def test_zero_device_minimum_can_reopen_charging(self):
        self.s[CHARGE].attributes["min"] = 0
        self.charge(0)
        self.plan.update(target_w=0)
        self.export(3000)
        await self.tick(30)
        await self.tick(30)
        self.assertEqual(self.t.calls, [100])

    async def test_high_initial_limit_and_low_bms_current(self):
        self.s[fixtures.BMS].state = "5"  # 500 V * 5 A, min 10, step 100.
        await self.tick(30)
        await self.tick(30)
        self.assertEqual(self.t.calls, [2410])
        self.export(14000)
        for _ in range(3):
            await self.tick(30)
        self.assertEqual(self.t.calls, [2410])

    async def test_hard_cap_can_capture_clipping_without_continuous_ramp(self):
        self.charge(10)
        self.export(14000)
        self.plan.update(target_w=14000)
        self.plan["day"]["charge_hint_w"] = 210
        for _ in range(12):
            await self.tick(30)
        self.assertEqual(self.t.calls, [110, 210, 310])
        self.export(11000)
        await self.tick(30)
        await self.tick(30)
        self.assertEqual(self.t.calls[-1], 210)
        self.export(14000)
        for _ in range(4):
            await self.tick(30)
        self.assertEqual(self.t.calls, [110, 210, 310, 210])

    async def test_no_blind_probe_when_battery_is_full(self):
        self.charge(10)
        self.export(14000)
        self.plan.update(target_w=14000, soc_pct=100)
        self.s["sensor.battery_level"].state = "100"
        for _ in range(3):
            await self.tick(30)
        self.assertFalse(self.t.calls)

    async def test_prediction_above_real_pv_does_not_cycle_charge_limit(self):
        self.charge(10)
        self.plan.update(target_w=14000)
        self.plan["day"]["charge_hint_w"] = 12000
        self.m.params["charge_gain"] = 3000
        for _ in range(12):
            self.export(14010 - float(self.s[CHARGE].state))
            await self.tick(30)
        self.assertEqual(self.t.calls, [110, 10])
        self.plan.update(revision="d"*32)
        await self.tick(30)
        await self.tick(30)
        self.assertEqual(self.t.calls, [110, 10, 110])

    async def test_clipping_tolerance_is_bounded_and_honors_zero_band(self):
        self.charge(10)
        self.plan.update(target_w=14000)
        self.export(13890)
        await self.tick(30)
        await self.tick(30)
        self.assertFalse(self.t.calls)
        self.export(13999)
        with patch.dict(self.m.params, dead_band=0):
            await self.tick(30)
            await self.tick(30)
            self.assertFalse(self.t.calls)
        for _ in range(4):
            await self.tick(30)
        self.assertEqual(self.t.calls, [110])

    async def test_missing_hardware_or_mismatched_meter_still_blocks_control(self):
        for key, value in (("sensor.export_power_raw","6000"), (PHYSICAL,"unavailable"),
                           ("sensor.battery_level","unknown"),(fixtures.BMS,"0"),
                           ("sensor.battery_voltage","nan"), ("sensor.export_power_limit","10000")):
            with self.subTest(key=key), patch.object(self.s[key], "state", value):
                await self.tick(30)
                await self.tick(30)
                self.assertIsNone(self.m.model_target_w)
                self.assertFalse(self.t.calls)

    async def test_rate_limit_survives_revisions_and_step_reversals(self):
        self.charge(10)
        self.export(8000)
        self.plan.update(target_w=0)
        await self.tick()
        for i in range(1, 13):
            self.plan.update(revision=f"{i:032x}")
            await self.tick(5)
            self.assertEqual(len(self.t.calls), i//6)
        self.assertEqual(self.t.calls, [110, 210])
        self.plan.update(target_w=13000)
        await self.tick()
        await self.tick(29)
        self.assertEqual(self.t.calls, [110, 210])
        await self.tick()
        self.assertEqual(self.t.calls, [110, 210, 110])
        self.assertEqual(self.m._ramp(500), (500, 150))
        self.assertEqual(self.m._ramp(25), (100, 30))

    async def test_takeover_trims_idle_room_but_preserves_actual_charging(self):
        from types import SimpleNamespace
        self.charge(18010)
        feedback = SimpleNamespace(state="0", attributes={"unit_of_measurement": "kW"})
        self.s["sensor.battery_charging_power"] = feedback
        await self.tick()
        await self.tick(4)
        self.assertFalse(self.t.calls)
        feedback.state = "0.4"
        await self.tick()
        self.assertEqual(self.t.calls, [410])
        await self.tick(30)
        await self.tick(30)
        self.assertEqual(self.t.calls, [410, 310])
        await self.m.set_model(False)
        self.assertEqual(self.t.calls[-1], 18010)

    async def test_solar_calculation_and_device_ack_do_not_reset_high_limit(self):
        self.charge(10010)
        self.export(900)
        await self.tick()
        self.m._model_journal = dict(entity_id=CHARGE, baseline=10, previous=9910, command=10010)
        policy = self.t.planner.sem_policy
        self.t.planner.sem_policy = lambda m: None
        self.t.planner.surplus_refresh_pending = lambda m: True
        await self.tick()
        self.assertTrue(self.m._holding_charge)
        self.assertFalse(self.t.calls)
        self.t.planner.sem_policy = policy
        self.plan.update(revision="c"*32, target_w=8000)
        await self.tick()
        self.assertFalse(self.m._holding_charge)
        self.assertEqual(self.m.model_target_w, 8000)
        self.s[PHYSICAL].state="9910"
        self.m._model_ack=self.m.hass.loop.time()+12
        await self.tick()
        self.assertTrue(self.m._holding_charge)
        self.assertFalse(self.t.calls)
        self.s[PHYSICAL].state="10010"
        await self.tick()
        await self.tick(30)
        self.assertEqual(self.t.calls, [9910])
        self.t.planner.sem_policy = lambda m: None
        self.t.planner.surplus_refresh_pending = lambda m: False
        await self.tick()
        self.assertEqual(self.t.calls, [9910, 10])

    async def test_new_meter_during_store_cancels_only_pending_step(self):
        self.charge(10010)
        self.export(2000)
        await self.tick()
        self.m._model_journal = dict(entity_id=CHARGE, baseline=10, previous=9910, command=10010)
        original = self.m.persist
        async def meter_update():
            await original()
            self.export(2100)
        with patch.object(self.m, "persist", meter_update):
            await self.tick(30)
        self.assertEqual(self.t.calls, [])
        self.assertEqual(self.m._model_journal["command"], 10010)
        await self.tick()
        await self.tick(30)
        self.assertEqual(self.t.calls, [9910])

    async def test_bms_lower_limit_wins_even_with_more_export_available(self):
        self.charge(10010)
        self.export(14000)
        self.s[fixtures.BMS].state="8"
        await self.tick()
        self.assertEqual(self.t.calls, [3910])

    async def test_unavailable_meter_cannot_authorize_takeover_trim(self):
        from types import SimpleNamespace
        self.charge(10010)
        meter = SimpleNamespace(state="0", attributes={"unit_of_measurement": "W", "restored": True})
        self.s["sensor.battery_charging_power"] = meter
        await self.tick()
        await self.tick(6)
        self.assertFalse(self.t.calls)
        await self.tick(24)
        self.assertEqual(self.t.calls, [9910])

    async def test_native_automatic_target_records_zero_and_clears_on_off(self):
        from types import SimpleNamespace
        import sys
        class Sensor:
            pass
        with patch.dict(sys.modules, {"homeassistant.components.sensor": SimpleNamespace(SensorEntity=Sensor)}):
            from sungrow_grid_pid.sensor import ActiveExportTarget, async_setup_entry
        sensors = []
        await async_setup_entry(self.m.hass, self.m.entry, sensors.extend)
        target, = [s for s in sensors if isinstance(s, ActiveExportTarget)]
        self.assertEqual(target.entity_id, "sensor.sem_active_export_target")
        self.assertIsNone(target.native_value)
        self.plan.update(target_w=0)
        await self.tick()
        self.assertEqual(target.native_value, 0)
        self.assertEqual(target.extra_state_attributes["ramp_w_min"], 200)
        await self.m.set_model(False)
        self.assertIsNone(target.native_value)

    async def test_brief_meter_mismatch_with_confirmed_limit_freezes_all_steps(self):
        self.charge(10010)
        self.export(5000)
        await self.tick()
        self.m._model_journal = dict(entity_id=CHARGE, baseline=10, previous=9910, command=10010)
        self.s["sensor.export_power_raw"].state = "5100"
        await self.tick()
        await self.tick(3)
        self.assertTrue(self.m._holding_charge)
        self.assertFalse(self.t.calls)
        self.export(5100)
        await self.tick()
        self.assertFalse(self.m._holding_charge)
        self.assertEqual(self.m._model_charge(), 10010)
        self.s["sensor.export_power_raw"].state = "4900"
        await self.tick()
        await self.tick(5)
        self.assertEqual(self.t.calls, [10])
        self.assertIsNone(self.m.model_target_w)
