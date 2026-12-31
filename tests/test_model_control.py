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
        self.assertEqual(display, {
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
