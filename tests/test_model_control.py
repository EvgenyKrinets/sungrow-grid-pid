"""End-to-end SEM ticks against a local fake planner, Store and HA states."""
from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
import sys
import unittest
from unittest.mock import AsyncMock, Mock, patch

from test_restart_restore import FakeHass, FakeEntry, STORE_KEY, manager_module, switch_module


class ModelControlTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.now = datetime(2026, 12, 31, 10, tzinfo=timezone.utc)
        self.hass = FakeHass({"enabled": True})
        self.m, _ = await manager_module.setup_manager(self.hass, FakeEntry())
        self.m._ready = True
        self.m._tariff_now = lambda: self.now
        self.m.params["delay"] = 0
        self.states = self.hass.states.values
        for key in ("sensor.export", "number.charge", "sensor.soc", "number.reserve"):
            self.states[key].last_reported = self.now
            self.states[key].attributes["unit_of_measurement"] = (
                "W" if key in ("sensor.export", "number.charge") else "%"
            )
        self.plan = dict(
            version=1, source="syf", date=self.now.date().isoformat(),
            issued_at=self.now.timestamp(), expires_at=self.now.timestamp() + 1800,
            target_w=0, baseline_w=10000, soc_pct=71.5, reserve_pct=20, gain=0.22,
            day={"sell": False, "morning_slots": [], "grid_kwh": 0.0},
        )
        self.planner = SimpleNamespace(
            request_sem_plan=Mock(), sem_plan=lambda manager: self.plan, control_reason="pending"
        )
        self.hass.data = {
            "solar_yield_forecast": {"syf": SimpleNamespace(
                entry=SimpleNamespace(entry_id="syf"), daily_planner=self.planner
            )},
            "sungrow_grid_pid": {self.m.entry.entry_id: self.m},
        }
        self.ack = True
        self.calls = self.hass.services.calls
        async def write(domain, service, data, blocking):
            self.calls.append((domain, service, data))
            if self.ack and domain == "number":
                self.states[data["entity_id"]].state = str(data["value"])
        self.hass.services.async_call = write

    async def activate(self):
        await self.m.set_model(True)
        await self.m.tick(None)

    def values(self):
        return [data["value"] for domain, _, data in self.calls if domain == "number"]

    async def test_adaptive_caps_schedule_and_monotonic_holdoff(self):
        self.planner.weather_contract = 2
        now = self.now.timestamp()
        self.plan.update(version=2, mode="fresh", revision="a"*32, checked_at=now,
                         adaptive=1, authorized_w=13000, target_w=8700)
        self.plan["day"].update(hold=False, morning_kwh=0.)
        self.m.params["delay"]=3600
        setting = self.m.setting
        def mapped(key):
            return "sensor.export_power" if key=="export_entity" else setting(key)
        self.m.setting=mapped
        self.states["sensor.export_power"]=self.states["sensor.export"]
        self.states["switch.export_power_limit"]=SimpleNamespace(state="on",attributes={})
        for key in ("number.export_power_limit","sensor.export_power_limit"):
            self.states[key]=SimpleNamespace(state="15000",attributes={"unit_of_measurement":"W"},
                                             last_reported=self.now)
        await self.activate()
        self.assertEqual(self.m.model_status,"active")
        for bad in (dict(authorized_w=8000), dict(authorized_w=15001), dict(authorized_w=True),
                    dict(adaptive=2),dict(target_w=14000),dict(revision=None),dict(revision="b"),
                    dict(day={"hold":False}),dict(day={**self.plan["day"],"hold":True})):
            with patch.dict(self.plan,bad):
                self.assertEqual(self.m._model_input()[0],"invalid_plan")
        for key,value in (("switch.export_power_limit","off"),("number.export_power_limit","14500")):
            with patch.object(self.states[key],"state",value):
                self.assertEqual(self.m._model_input()[0],"invalid_plan")
        for key in ("number.reserve","number.charge","sensor.soc","sensor.export_power_limit"):
            with patch.object(self.states[key],"last_reported",self.now-timedelta(seconds=601)):
                self.assertNotEqual(self.m._model_input()[0],"active")
        self.plan["target_w"]=8100
        self.assertEqual(self.m._model_input()[0],"settling")
        self.m._adaptive_time-=901
        self.assertEqual(self.m._model_input()[0],"active")
        self.assertFalse(self.calls)

    async def test_paused_restore_guard_publishes_no_transient_unblocked_state(self):
        self.maximum_limit()
        self.plan=None
        self.planner.control_reason="night"
        await self.activate()
        seen=[]
        with patch.object(self.m,"notify",lambda:seen.append(self.m.restore_blocked)):
            await self.m.tick(None)
        self.assertTrue(seen and all(seen))
        self.assertFalse(self.calls)

    async def test_hourly_peer_never_extends_plan_or_accepts_an_older_contract(self):
        self.planner.weather_contract = 2
        await self.m.set_model(True)
        self.assertEqual(self.m._model_input()[0], "invalid_plan")
        now = self.now.timestamp()
        self.plan.update(version=2, mode="fresh", checked_at=now-3540, expires_at=now+60)
        self.assertEqual(self.m._model_input()[0], "active")
        for change in (dict(checked_at=now+1), dict(checked_at=now-3600),
                       dict(checked_at=float("nan")), dict(expires_at=now+61),
                       dict(checked_at=now, expires_at=now+1801), dict(mode="cached")):
            with patch.dict(self.plan, change):
                self.assertEqual(self.m._model_input()[0], "invalid_plan")
        for version in (1, 3, True):
            self.planner.weather_contract = version
            self.assertEqual(self.m._model_input()[0], "invalid_plan")
        self.assertFalse(self.calls)

    async def test_pending_hour_retains_only_same_lease_and_freezes_pid(self):
        self.planner.weather_contract, self.planner.weather_hold_seconds = 2, 30
        stamp = self.now.timestamp()
        self.plan.update(version=2, mode="fresh", revision="a" * 32,
                         checked_at=stamp-3599, expires_at=stamp+31)
        self.m.params["delay"] = 10
        await self.activate()
        self.assertEqual(self.m.model_status, "active")
        self.now += timedelta(seconds=1)
        self.assertEqual(self.m._model_input()[0], "invalid_plan")
        self.plan["mode"] = "checking"
        for change in (dict(revision="b" * 32), dict(expires_at=stamp+30),
                       dict(gain=.5), dict(target_w=2000), dict(issued_at=stamp+1)):
            with patch.dict(self.plan, change):
                self.assertEqual(self.m._model_input()[0], "invalid_plan")
        for name, age in (("sensor.export", 31), ("sensor.soc", 601),
                          ("number.reserve", 601), ("number.charge", 601)):
            with patch.object(self.states[name], "last_reported", self.now-timedelta(seconds=age)):
                self.assertEqual(self.m._model_input()[0], "telemetry")
        for i in (1, 15, 30):
            self.now = datetime.fromtimestamp(stamp+i, timezone.utc)
            await self.m.tick(None)
            self.assertEqual(self.m.model_status, "active")
            self.assertEqual(self.m.model_expires_at, stamp+31)
            self.assertIsNone(self.m.started)
            self.assertFalse(self.calls)
        self.now += timedelta(seconds=1)
        await self.m.tick(None)
        self.assertIsNone(self.m.model_target_w)
        self.assertFalse(self.calls)

    async def test_cache_releases_active_target_cannot_command_and_requires_live_readings(self):
        await self.activate()
        self.assertTrue(self.m._model_journal)
        self.planner.weather_contract = 2
        now = self.now.timestamp()
        self.plan = dict(version=2, source="syf", mode="cached", checked_at=now-10740,
                         valid_until=now+60, date=self.now.date().isoformat(),
                         reserve_pct=20, baseline_w=10000)
        await self.m.tick(None)
        self.assertIsNone(self.m._model_journal)
        self.assertIsNone(self.m.model_target_w)
        self.assertEqual(self.m._model_input(), ("cached", None))
        before = list(self.calls)
        for name, age in [("sensor.export", 31), ("number.charge", 601),
                          ("number.reserve", 601), ("sensor.soc", 601)]:
            with patch.object(self.states[name], "last_reported", self.now-timedelta(seconds=age)):
                self.assertEqual(self.m._model_input()[0], "telemetry")
        for change in (dict(checked_at=now-10800), dict(valid_until=now+61), dict(target_w=0),
                       dict(baseline_w=0), dict(sell=True), dict(gain=1), dict(valid_until=now)):
            with patch.dict(self.plan, change):
                self.assertEqual(self.m._model_input()[0], "invalid_plan")
        self.assertEqual(self.calls, before)

    async def test_default_off_does_not_consult_syf(self):
        self.assertEqual((self.m.model_enabled, self.m.model_status), (False, "off"))
        await self.m.tick(None)
        self.assertEqual(self.values(), [10])
        self.planner.request_sem_plan.assert_not_called()

    async def test_switch_permissions_and_real_entity_id(self):
        switch = switch_module.ModelSwitch(self.m)
        switch.entity_id = "switch.control_renamed"
        await switch.async_added_to_hass()
        self.assertEqual(self.m.model_entity_id, switch.entity_id)
        self.hass.auth = SimpleNamespace(async_get_user=AsyncMock(return_value=SimpleNamespace(is_admin=False)))
        switch.hass = self.hass
        switch._context = SimpleNamespace(user_id="abc")
        with patch.dict(sys.modules, {"homeassistant.exceptions": SimpleNamespace(HomeAssistantError=ValueError)}):
            with self.assertRaises(ValueError):
                await switch.async_turn_on()
        self.assertFalse(switch.is_on)
        self.hass.auth.async_get_user.return_value.is_admin = True
        await switch.async_turn_on()
        self.assertTrue(switch.is_on)
        await self.m.tick(None)
        attributes = switch.extra_state_attributes
        display = attributes.pop("display")
        owner=display.pop("dispatch")
        self.assertEqual(owner["owner"],"legacy")
        self.assertEqual(display, {
            "restore_blocked": False,
            "revision": None, "charge_readback": True,
            "version": 1, "base_w": 10000, "grid": True, "running": True, "solar": None,
            "soc": "sensor.soc", "reserve": "number.reserve", "export": "sensor.export",
        })
        self.assertEqual(attributes, {
            "sem_model_control": True,
            "model_status": "active", "reason": "active", "target_w": 0,
            "expires_at": self.plan["expires_at"], "gain": 0.22
        })
        await switch.async_turn_off()
        self.assertFalse(switch.is_on)

    async def test_revision_is_acknowledged_only_at_selection(self):
        self.plan["revision"] = "a" * 32
        await self.activate()
        switch = switch_module.ModelSwitch(self.m)
        self.plan = dict(self.plan, revision="b" * 32)
        self.assertEqual(switch.extra_state_attributes["display"]["revision"], "a" * 32)
        await self.m.tick(None)
        self.assertEqual(switch.extra_state_attributes["display"]["revision"], "b" * 32)
        await self.m.set_model(False)
        self.assertIsNone(switch.extra_state_attributes["display"]["revision"])

    async def test_display_only_reads_peer_and_preserves_paused_target(self):
        await self.activate()
        self.plan = None
        self.planner.control_reason = "weather"
        await self.m.tick(None)
        evidence = {"version": 1, "weather": "age", "accepted": False}
        self.planner.display_status = Mock(return_value=evidence)
        service_count = len(self.calls)
        request_count = self.planner.request_sem_plan.call_count
        switch = switch_module.ModelSwitch(self.m)
        a = switch.extra_state_attributes
        self.assertEqual(a["model_status"], "paused")
        self.assertIsNone(a["target_w"])
        self.assertEqual(a["display"]["base_w"], 10000)
        self.assertEqual(a["display"]["solar"], evidence)
        self.planner.display_status.side_effect = RuntimeError()
        self.m.forced = True
        self.assertFalse(switch.extra_state_attributes["display"]["running"])
        self.assertIsNone(switch.extra_state_attributes["display"]["solar"])
        self.assertEqual(request_count, self.planner.request_sem_plan.call_count)
        self.assertEqual(service_count, len(self.calls))

    async def test_zero_is_real_temporary_target_and_off_reverts(self):
        await self.activate()
        self.assertEqual(self.m.model_target_w, 0)
        self.assertEqual(self.m.params["export_target"], 10000)
        self.assertEqual(self.values(), [4000])
        self.assertTrue(self.hass.persisted[STORE_KEY]["model_enabled"])
        await self.m.set_model(False)
        self.assertEqual(self.values(), [4000, 1000])
        self.assertTrue(all(c[:2] == ("number", "set_value") for c in self.calls))
        self.assertIsNone(self.hass.persisted[STORE_KEY]["model_journal"])
        self.assertIsNone(self.m.started)
        self.assertIsNone(self.m.model_target_w)
        self.assertEqual(self.m.model_status, "off")

    async def test_off_following_multiple_steps_restores_first_value(self):
        await self.activate()
        await self.m.tick(None)
        await self.m.set_model(False)
        self.assertEqual(self.values(), [4000, 7000, 1000])

    async def test_unchanged_plan_refresh_preserves_delay(self):
        self.m.params["delay"] = 20
        await self.activate()
        self.now += timedelta(seconds=15)
        self.plan["issued_at"] += 15
        await self.m.tick(None)
        self.assertFalse(self.calls)
        self.now += timedelta(seconds=5)
        await self.m.tick(None)
        self.assertEqual(self.values(), [4000])
        self.plan["target_w"] = 15000
        self.now += timedelta(seconds=1)
        await self.m.tick(None)
        self.assertEqual(self.m.direction, -1)
        self.assertEqual(self.m.started, self.now)
        self.assertEqual(self.values(), [4000])

    async def test_no_gain_means_regular_sem_pid(self):
        self.plan.update(gain=0, target_w=10000)
        await self.activate()
        self.assertEqual(self.values(), [10])
        self.assertIsNone(self.m._model_journal)
        await self.m.set_model(False)
        self.assertEqual(self.values(), [10])

    async def test_unsafe_proposals_refused(self):
        self.m.params["delay"] = 10
        await self.m.set_model(True)
        complete = self.plan
        for change in [
            {"date": "2027-01-01"}, {"issued_at": self.now.timestamp() + 1},
            {"expires_at": self.now.timestamp()}, {"expires_at": self.now.timestamp() + 1801},
            {"version": True}, {"source": "other"}, {"baseline_w": 9000},
            {"target_w": 17001}, {"target_w": -100}, {"target_w": 1301},
            {"target_w": False}, {"target_w": float("nan")}, {"gain": 0}, {"gain": float("inf")},
            {"day": {"sell": True}}, {"day": {"grid_kwh": 1}}, {"day": {"morning_kwh": 1}},
            {"soc_pct": 110}, {"reserve_pct": -1},
        ]:
            with self.subTest(change=change):
                self.plan = {**complete, **change}
                await self.m.tick(None)
                self.assertEqual(self.m.model_reason, "invalid_plan")
                self.assertIsNone(self.m.model_target_w)
        self.assertFalse(self.calls)

    def maximum_limit(self):
        charge = self.states["number.charge"]
        charge.attributes.update(min=10, max=25000, step=100)
        charge.state = "25000"
        return charge

    async def test_limit_readback_endpoints_grid_and_invalid_values(self):
        charge = self.maximum_limit()
        for value in (10, 110, 1510, 24910, 25000):
            with self.subTest(value=value):
                charge.state = str(value)
                self.assertEqual(self.m._model_charge(), value)
                self.assertEqual(charge.state, str(value))
        for value in (9.9999, 11, 1000, 24999, 24999.9999, 25000.0001, 25010,
                      "nan", "inf", "-inf", "unavailable", "unknown", None):
            with self.subTest(value=value):
                charge.state = value if value is None else str(value)
                self.assertEqual(self.m._model_input(), ("telemetry", None))
        del self.states["number.charge"]
        self.assertEqual(self.m._model_input(), ("telemetry", None))

    async def test_maximum_requires_valid_metadata(self):
        charge = self.maximum_limit()
        for key in ("min", "max", "step"):
            with self.subTest(missing=key), patch.dict(charge.attributes):
                del charge.attributes[key]
                self.assertEqual(self.m._model_input(), ("telemetry", None))
            for bad in (None, True, "bad", float("inf"), -float("inf"), float("nan"), -1):
                with self.subTest(key=key, bad=bad), patch.dict(charge.attributes, {key: bad}):
                    self.assertEqual(self.m._model_input(), ("telemetry", None))
        for attrs in ({"step": 0}, {"min": 25001}, {"min": 25000}, {"step": 25000},
                      {"restored": True}, {"unit_of_measurement": "kW"}):
            with self.subTest(attrs=attrs), patch.dict(charge.attributes, attrs):
                self.assertEqual(self.m._model_input(), ("telemetry", None))

    async def test_maximum_readback_allows_plan_but_preserves_other_interlocks(self):
        charge = self.maximum_limit()
        self.plan["baseline_w"] = self.m.params["export_target"] = 2000
        self.states["sensor.export"].state = "7300"
        self.plan["revision"] = "c" * 32
        await self.activate()
        switch = switch_module.ModelSwitch(self.m)
        attrs = switch.extra_state_attributes
        self.assertEqual(self.m._model_input()[0], "active")  # readback is valid
        self.assertEqual((attrs["model_status"], attrs["target_w"]), ("paused", None))
        self.assertEqual(attrs["reason"], "restore_unverified")
        self.assertTrue(attrs["display"]["restore_blocked"])
        self.assertFalse(attrs["display"]["running"])
        self.assertIsNone(attrs["display"]["revision"])
        self.assertIsNone(attrs["display"]["charge_readback"])
        for entity, age in (("sensor.export", 30), ("sensor.soc", 600)):
            with self.subTest(entity=entity), patch.object(
                    self.states[entity], "last_reported", self.now - timedelta(seconds=age)):
                self.assertEqual(self.m._model_input()[0], "active")
                self.states[entity].last_reported -= timedelta(seconds=1)
                await self.m.tick(None)
                self.assertEqual(self.m.model_reason, "telemetry")
                self.assertIsNone(self.m.model_target_w)
        with patch.object(self.states["number.reserve"], "state", "21"):
            await self.m.tick(None)
            self.assertEqual(self.m.model_reason, "telemetry")
        with patch.dict(self.plan, expires_at=self.now.timestamp()):
            await self.m.tick(None)
            self.assertEqual(self.m.model_reason, "invalid_plan")
        self.plan = None
        for reason in ("weather", "battery", "tariff"):
            self.planner.control_reason = reason
            await self.m.tick(None)
            self.assertEqual((self.m.model_status, self.m.model_reason), ("paused", reason))
            self.assertIsNone(self.m.model_target_w)
        self.assertEqual(charge.state, "25000")
        self.assertFalse(self.calls)

    async def test_maximum_is_not_a_write_or_restore_permission(self):
        charge = self.maximum_limit()
        charge.state = "24910"
        self.m.params["delay"] = 60
        await self.activate()
        with self.assertRaises(ValueError):
            await self.m._adjust_charge("number.charge", 24910, 25000, 5000)
        self.assertIsNone(self.m._model_journal)
        self.m._model_journal = dict(entity_id="number.charge", baseline=25000,
                                     previous=24910, command=24910)
        with self.assertLogs(level="WARNING"):
            await self.m.set_model(False)
        self.assertEqual(self.m.model_reason, "write_failed")
        self.assertIsNotNone(self.m._model_journal)
        self.assertFalse(self.calls)

    async def test_cannot_lower_a_limit_we_could_not_restore(self):
        charge = self.maximum_limit()
        self.plan["target_w"] = 15000
        await self.activate()
        for _ in range(3):
            await self.m.tick(None)
            self.assertEqual(self.m.model_reason, "restore_unverified")
            self.assertIsNone(self.m.started)
            self.assertTrue(self.m.restore_blocked)
        self.assertIsNone(self.m._model_journal)
        self.assertIsNone(self.hass.persisted[STORE_KEY]["model_journal"])
        self.plan = None
        self.planner.control_reason = "weather"
        await self.m.tick(None)
        self.assertEqual(self.m.model_reason, "weather")
        self.assertFalse(self.calls)
        self.assertEqual(charge.state, "25000")

    async def test_unverified_prior_never_arms_baseline_countdown(self):
        charge = self.maximum_limit()
        self.plan["target_w"] = self.plan["baseline_w"]
        await self.activate()
        for reason in ("weather", "night", "battery"):
            self.planner.control_reason, self.plan = reason, None
            await self.m.tick(None)
            self.assertTrue(self.m.restore_blocked)
            self.assertIsNone(self.m.started)
            self.assertEqual(self.m.model_reason, reason)
        self.assertFalse(await self.m._adjust_charge("number.charge", 25000, 24910, 5000))
        self.assertFalse(self.calls)
        self.assertEqual(charge.state, "25000")
        self.assertIsNone(self.m._model_journal)

    async def test_grid_aligned_limit_still_adjusts_and_restores(self):
        charge = self.maximum_limit()
        charge.state = "24910"
        self.plan["target_w"] = 15000
        await self.activate()
        await self.m.set_model(False)
        self.assertEqual(self.values(), [21910, 24910])

    async def test_recheck_restore_grid_after_store_yields(self):
        charge = self.maximum_limit()
        charge.attributes["step"] = 10
        self.plan["target_w"] = 15000
        self.m.params["charge_gain"] = 2990  # 22010 stays valid on both grids
        await self.m.set_model(True)
        save = self.m.persist

        async def change_step():
            await save()
            charge.attributes["step"] = 100

        with patch.object(self.m, "persist", change_step):
            await self.m.tick(None)
        self.assertEqual(self.m.model_reason, "restore_unverified")
        self.assertIsNone(self.hass.persisted[STORE_KEY]["model_journal"])
        await self.m.tick(None)
        self.assertFalse(self.calls)
        self.assertIsNone(self.m._model_journal)
        self.assertEqual(charge.state, "25000")

    async def test_missing_readback_during_store_never_authorizes_a_write(self):
        charge = self.maximum_limit()
        charge.state = "24910"
        self.plan["target_w"] = 15000
        await self.m.set_model(True)
        save = self.m.persist

        async def disconnect():
            await save()
            charge.state = "unavailable"

        with patch.object(self.m, "persist", disconnect):
            await self.m.tick(None)
        self.assertFalse(self.calls)
        self.assertIsNone(self.m._model_journal)
        self.assertIsNone(self.m.model_target_w)

    async def test_minimum_can_be_restored_exactly(self):
        charge = self.maximum_limit()
        charge.state = "10"
        await self.activate()
        await self.m.set_model(False)
        self.assertEqual(self.values(), [3010, 10])

    async def test_invalid_telemetry_and_units_block_model(self):
        self.m.params["delay"] = 10
        await self.m.set_model(True)
        for entity in ("sensor.soc", "number.reserve", "number.charge", "sensor.export"):
            with self.subTest(entity=entity):
                state = self.states[entity]
                with patch.dict(state.attributes, {"unit_of_measurement": "kW"}):
                    await self.m.tick(None)
                    self.assertEqual(self.m.model_reason, "telemetry")
                    self.assertIsNone(self.m.model_target_w)
        for entity, age in (("sensor.export", 31), ("sensor.soc", 601)):
            with patch.object(self.states[entity], "last_reported", self.now - timedelta(seconds=age)):
                await self.m.tick(None)
                self.assertEqual(self.m.model_reason, "telemetry")
        self.states["number.reserve"].state = "22"
        await self.m.tick(None)
        self.assertEqual(self.m.model_reason, "telemetry")
        self.assertFalse(self.calls)

    async def test_missing_or_multiple_sources_and_expired_plan_release(self):
        await self.activate()
        self.plan["expires_at"] = self.now.timestamp()
        await self.m.tick(None)
        self.assertEqual(self.values(), [4000, 1000])
        self.assertEqual(self.m.model_status, "paused")
        self.m.params["delay"] = 10
        for key in ("sungrow_grid_pid", "solar_yield_forecast"):
            with patch.dict(self.hass.data[key], {"other": object()}):
                await self.m.tick(None)
                self.assertEqual(self.m.model_reason, "no_source")
        del self.hass.data["solar_yield_forecast"]
        await self.m.tick(None)
        self.assertEqual(self.m.model_reason, "no_source")

    async def test_grid_target_off_never_enables_itself(self):
        self.m.enabled = False
        await self.activate()
        self.assertFalse(self.m.enabled)
        self.assertEqual(self.m.model_reason, "grid_off")
        self.assertFalse(self.calls)

    async def test_grid_switch_stop_restores_charge(self):
        await self.activate()
        await self.m.stop()
        self.assertEqual(self.values(), [4000, 1000])
        self.assertTrue(self.m.model_enabled)
        self.assertEqual(self.m.model_reason, "grid_off")

    async def test_manual_charge_change_cancels_without_overwrite(self):
        await self.activate()
        self.states["number.charge"].state = "2500"
        await self.m.tick(None)
        self.assertFalse(self.m.model_enabled)
        self.assertEqual(self.m.model_reason, "manual")
        self.assertEqual(self.values(), [4000])

    async def test_forced_session_not_interrupted(self):
        self.m.forced = self.m.morning_enabled = True
        await self.activate()
        self.assertTrue(self.m.forced)
        self.assertEqual(self.m.model_reason, "forced")
        self.assertFalse(self.calls)

    async def test_missing_forecast_blocks_morning_and_no_retrigger(self):
        self.m.params["delay"] = 10
        self.plan = None
        self.m.morning_enabled = True
        self.m.start_time = self.now.time()
        await self.activate()
        self.assertEqual(self.m.model_status, "waiting")
        self.assertEqual(self.m.morning_status, "blocked_by_model")
        await self.m.begin_forced()
        await self.m.set_model(False)
        await self.m.tick(None)
        self.assertFalse(self.m.forced)
        self.assertFalse(self.calls)

    async def test_restart_recovers_limit_before_new_offer(self):
        await self.activate()
        manager, _ = await manager_module.setup_manager(self.hass, FakeEntry())
        self.assertTrue(manager.model_enabled)
        self.assertIsNone(manager.model_target_w)
        self.assertEqual(manager.model_status, "restoring")
        await manager.resume_after_restore()
        self.assertEqual(self.values(), [4000, 1000])
        self.assertEqual(manager.model_status, "waiting")
        self.assertIsNone(manager.model_target_w)

    async def test_off_waits_for_delayed_device_response_and_revert(self):
        self.ack = False
        await self.activate()
        await self.m.set_model(False)
        self.assertEqual(self.m.model_status, "restoring")
        self.assertEqual(self.values(), [4000])
        self.states["number.charge"].state = "4000"
        await self.m.tick(None)
        self.assertEqual(self.m.model_status, "restoring")
        self.assertEqual(self.values(), [4000, 1000])
        await self.m.tick(None)
        self.assertEqual(self.values(), [4000, 1000])
        self.states["number.charge"].state = "1000"
        await self.m.tick(None)
        self.assertEqual(self.m.model_status, "off")
        self.assertIsNone(self.m._model_journal)

    async def test_off_while_persisting_prevents_send(self):
        await self.m.set_model(True)
        original_save = self.m.persist
        entered, resume = asyncio.Event(), asyncio.Event()
        async def persist():
            entered.set()
            await resume.wait()
            await original_save()
        self.m.persist = persist
        tick = asyncio.create_task(self.m.tick(None))
        await asyncio.wait_for(entered.wait(), timeout=1)
        stop = asyncio.create_task(self.m.set_model(False))
        await asyncio.sleep(0)
        resume.set()
        await asyncio.gather(tick, stop)
        self.assertFalse(self.m.model_enabled)
        self.assertIsNone(self.m.model_target_w)
        self.assertFalse(self.calls)

    async def test_failed_restore_keeps_journal_for_retry(self):
        await self.activate()
        with patch.object(self.hass.services, "async_call", AsyncMock(side_effect=RuntimeError)):
            await self.m.set_model(False)
        self.assertEqual(self.m.model_status, "error")
        self.assertIsNotNone(self.hass.persisted[STORE_KEY]["model_journal"])
        self.m._model_retry = 0
        await self.m.tick(None)
        self.assertEqual(self.m.model_status, "off")
        self.assertEqual(self.values(), [4000, 1000])

    async def test_changed_saved_target_cancels_plan_and_preserves_new_value(self):
        from importlib import import_module
        with patch.dict(sys.modules, {
            "homeassistant.components.number": SimpleNamespace(NumberEntity=type("Number", (), {})),
        }):
            numbers = import_module("sungrow_grid_pid.number")
            target = numbers.Parameter(self.m, "export_target", numbers.PARAMETERS["export_target"])
            target.async_write_ha_state = Mock()
            await self.activate()
            await target.async_set_native_value(7400)
            self.assertFalse(self.m.model_enabled)
            self.assertEqual(self.m.model_reason, "manual")
            self.assertEqual(self.m.params["export_target"], 7400)
            self.assertEqual(self.values(), [4000, 1000])
            self.assertIsNone(self.m.started)

    async def test_limit_changed_during_delay_prevents_first_write(self):
        self.m.params["delay"] = 10
        await self.activate()
        self.states["number.charge"].state = "2300"
        self.now += timedelta(seconds=10)
        await self.m.tick(None)
        self.assertEqual(self.m.model_reason, "manual")
        self.assertFalse(self.m.model_enabled)
        self.assertFalse(self.calls)

    async def test_store_failure_cannot_authorize_or_retain_a_plan(self):
        with patch.object(self.m, "persist", AsyncMock(side_effect=OSError)):
            with self.assertRaises(OSError):
                await self.m.set_model(True)
            self.assertFalse(self.m.model_enabled)
        await self.activate()
        with patch.object(self.m, "persist", AsyncMock(side_effect=OSError)):
            with self.assertRaises(OSError):
                await self.m.set_model(False)
        self.assertFalse(self.m.model_enabled)
        self.assertIsNone(self.m.model_target_w)
        await self.m.tick(None)
        self.assertEqual(self.values(), [4000, 1000])

    async def test_plan_cannot_span_midnight(self):
        self.now = self.now.replace(hour=23, minute=59)
        for key in ("sensor.export", "sensor.soc"):
            self.states[key].last_reported = self.now
        self.plan.update(issued_at=self.now.timestamp(), expires_at=self.now.timestamp()+120)
        self.m.params["delay"] = 600
        await self.activate()
        self.assertEqual(self.m.model_reason, "invalid_plan")
        self.assertIsNone(self.m.model_target_w)

    async def test_tariff_and_import_continue_during_model_pause(self):
        self.m.params["delay"] = 600
        self.m.tariff_enabled = self.m.import_enabled = True
        self.planner.control_reason = "weather"
        self.plan = None
        with patch.object(self.m, "_tick_import", AsyncMock()) as run_import:
            await self.activate()
            run_import.assert_awaited_once()
        self.assertEqual(self.m.model_reason, "weather")
        self.assertEqual(self.m._tariff_applied_mode, "standard")
        self.assertEqual(self.calls, [("scene", "turn_on", {"entity_id": "scene.self"})])

    async def test_inflight_write_is_recovered_on_off(self):
        await self.m.set_model(True)
        write = self.hass.services.async_call
        entered, resume = asyncio.Event(), asyncio.Event()
        async def delayed(*args, **kwargs):
            entered.set()
            await resume.wait()
            await write(*args, **kwargs)
        self.hass.services.async_call = delayed
        tick = asyncio.create_task(self.m.tick(None))
        await asyncio.wait_for(entered.wait(), timeout=1)
        stop = asyncio.create_task(self.m.set_model(False))
        await asyncio.sleep(0)
        resume.set()
        await asyncio.gather(tick, stop)
        self.assertEqual(self.m.model_status, "off")
        self.assertEqual(self.values(), [4000, 1000])
