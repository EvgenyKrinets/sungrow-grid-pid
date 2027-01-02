"""Sungrow Energy Manager: deterministic stepped export control and morning discharge."""
from __future__ import annotations

import logging
import asyncio
import math
from datetime import datetime, time, timedelta

from homeassistant.core import callback
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.storage import Store
from .tariff import is_discount_time, schedule_snapshot
from .import_control import next_limit
from .model_control import ModelControl
from .telemetry import Telemetry
from .forecast_owner import ForecastOwner

_LOGGER = logging.getLogger(__name__)
OLD_AUTOMATION = "automation.simple_grid_battery_controller"


def numeric(hass, entity):
    state = hass.states.get(entity) if entity else None
    if state is None:
        return None
    try:
        result = float(state.state)
        return result if math.isfinite(result) else None
    except (ValueError, TypeError):
        return None


class EnergyManager(ForecastOwner, ModelControl):
    """No direct battery control until user enables the manager switch."""

    def __init__(self, hass, entry):
        self.hass, self.entry = hass, entry
        options = {**entry.data, **entry.options}
        self._telemetry = Telemetry(hass, options)
        rate = options.get("ramp_w_min", 200)
        self.ramp_w_min = rate if type(rate) in (int, float) and 100 <= rate <= 1000 else 200
        self.enabled = False
        self.morning_enabled = False
        self.tariff_enabled = False
        self.import_enabled = False
        self.import_status = "Import off"
        self.import_step = 0.0
        self.import_baseline = None
        self.import_last_command = None
        self.import_direction = 0
        self.import_since = None
        self.import_last_sample = None
        self.import_settle_until = 0.0
        self._saved_tariff_enabled = None
        self.tariff_start = time(23, 0)
        self.tariff_end = time(7, 0)
        self.tariff_days = set((6, 0, 1, 2, 3))
        self.tariff_status = "Off"
        self._tariff_applied_mode = None
        self._tariff_retry_at = 0.0
        self._saved_enabled = None
        self._saved_morning_enabled = None
        self._ready = False
        self._resume_scene_pending = False
        self._resume_retry_at = 0.0
        self.exit_requested = False
        self.params = {
            "import_target": 15000.0,
            "import_dead_band": 500.0,
            "import_delay": 2.0,
            "export_target": 10000.0,
            "dead_band": 1000.0,
            "delay": 600.0,
            "charge_gain": 3000.0,
            "empty_soc": 30.0,
            "discharge_power": 8000.0,
        }
        self.start_time = time(5, 0)
        self.direction = 0
        self.started = None
        self.last_run_date = None
        self.last_run_time = None
        self.last_attempt_minute = None
        self.forced = False
        self.status = "Stopped"
        self.morning_status = "Not run yet"
        self.listeners = []
        self._tick_lock = asyncio.Lock()
        self._init_model({})
        self._init_owner({})
        self._store = Store(hass, 1, "sungrow_energy_manager_" + entry.entry_id)

    async def persist(self):
        """Persist intended switch states together with ongoing discharge state."""
        await self._store.async_save({
            "enabled": self.enabled,
            "model_enabled": self.model_enabled,
            "model_journal": self._model_journal,
            "solar_master": self._had_master or self.paired_master,
            "solar_morning": self._morning_owner,
            "solar_morning_seen": self._morning_seen,
            "solar_night": self._night_owner,
            "solar_window": self._window_seen,
            "morning_enabled": self.morning_enabled,
            "tariff_enabled": self.tariff_enabled,
            "import_enabled": self.import_enabled,
            "import_baseline": self.import_baseline,
            "import_last_command": self.import_last_command,
            "tariff_days": sorted(self.tariff_days),
            "forced": self.forced,
            "exit_requested": self.exit_requested,
            "last_run": self.last_run_date.isoformat() if self.last_run_date else None,
            "last_run_time": self.last_run_time,
        })

    def source_id(self, key):
        return self._telemetry.source_id(key)

    def setting(self, name):
        configured = self.entry.options.get(name, self.entry.data.get(name, ""))
        if not configured and name in ("soc_entity", "reserve_soc_entity") and name not in self.entry.options:
            default = "sensor.battery_level" if name == "soc_entity" else "number.battery_reserved_soc_for_backup"
            candidate = self.source_id(default)
            if self.hass.states.get(candidate):
                try:
                    self._telemetry._identity(default)
                    return candidate
                except ValueError:
                    pass
        if configured or name != "discount_scene_entity" or name in self.entry.options:
            return configured
        # Existing Sungrow scene can be activated manually in Home Assistant.
        # Find it by its exact friendly name; do not guess an entity ID or
        # choose between duplicates, and respect an explicit user selection.
        matches = [
            state.entity_id
            for state in self.hass.states.async_all("scene")
            if str(state.attributes.get("friendly_name", "")).strip().casefold()
            == "self-consumption mode (no battery discharge)"
        ]
        return matches[0] if len(matches) == 1 else ""

    def add_listener(self, callback_fn):
        self.listeners.append(callback_fn)

    def notify(self):
        for listener in list(self.listeners):
            listener()

    async def _disable_legacy(self):
        """Never allow the old PID and SEM to command the battery together."""
        for state in self.hass.states.async_all("automation"):
            if state.entity_id == OLD_AUTOMATION or state.attributes.get("friendly_name", "").lower() == "simple grid battery controller":
                if state.state == "on":
                    await self.hass.services.async_call("automation", "turn_off", {"entity_id": state.entity_id}, blocking=True)

    def _import_values(self):
        source = self.hass.states.get("sensor.import_power")
        limit = self.hass.states.get("number.battery_max_discharge_power")
        if source is None or limit is None:
            return None
        if source.attributes.get("unit_of_measurement") != "W" or limit.attributes.get("unit_of_measurement") != "W":
            return None
        try:
            actual = float(source.state)
            current = float(limit.state)
            low = float(limit.attributes["min"])
            high = float(limit.attributes["max"])
            step = float(limit.attributes["step"])
            if not all(math.isfinite(x) for x in (actual,current,low,high,step)) or not (0 <= actual and 0 <= low <= current <= high and step > 0):
                return None
            return source, actual, current, low, high, step
        except (ValueError, TypeError, KeyError):
            return None

    async def _write_import_limit(self, value):
        await self.hass.services.async_call("number", "set_value",
            {"entity_id": "number.battery_max_discharge_power", "value": value}, blocking=True)

    async def _release_import(self):
        """Restore only a limit still owned by this controller; never overwrite an external change."""
        self.import_direction = 0
        self.import_since = None
        self.import_step = 0.0
        if self.import_baseline is None:
            return True
        state = self.hass.states.get("number.battery_max_discharge_power")
        try:
            current = float(state.state)
            low = float(state.attributes["min"])
            high = float(state.attributes["max"])
            if not all(math.isfinite(x) for x in (current,low,high)) or not low <= self.import_baseline <= high:
                raise ValueError("Invalid restore range")
            if current == self.import_last_command:
                await self._write_import_limit(self.import_baseline)
        except Exception:
            self.import_status = "Import restore pending"
            self.notify()
            return False
        self.import_baseline = self.import_last_command = None
        self.import_settle_until = self.hass.loop.time() + 2
        await self.persist()
        return True

    async def set_import(self, enabled):
        async with self._tick_lock:
            self.import_enabled = enabled
            if not enabled:
                restored = await self._release_import()
                self.import_status = "Import off" if restored else "Import restore pending"
            else:
                self.import_status = "Import waiting"
                self.import_since = None
                self.import_direction = 0
            await self.persist()
            self.notify()

    async def _tick_import(self):
        if not self.import_enabled:
            if self.import_baseline is not None:
                await self._release_import()
            return
        if self.forced or self._resume_scene_pending:
            self.import_status = "Import paused"
            self.notify()
            return
        now = self.hass.loop.time()
        if now < self.import_settle_until:
            return
        source = self.hass.states.get("sensor.import_power")
        actual = numeric(self.hass, "sensor.import_power")
        target = self.params["import_target"]
        band = self.params["import_dead_band"]
        # No compensation is needed below the threshold if we own no limit.
        # Do not require battery telemetry or fresh repeated zero readings to idle.
        if (source is not None and source.attributes.get("unit_of_measurement") == "W"
                and actual is not None and 0 <= actual <= target + band
                and self.import_baseline is None):
            self.import_step = 0.0
            self.import_direction = 0
            self.import_since = None
            limit = self.hass.states.get("number.battery_max_discharge_power")
            current = numeric(self.hass, "number.battery_max_discharge_power")
            at_minimum = False
            if limit is not None and current is not None:
                try:
                    minimum = float(limit.attributes["min"])
                    at_minimum = math.isfinite(minimum) and current <= minimum
                except (KeyError, ValueError, TypeError):
                    pass
            self.import_status = "Import discharge minimum reached" if actual < target-band and at_minimum else "Import within limits"
            self.notify()
            return
        values = self._import_values()
        soc = numeric(self.hass, self.setting("soc_entity"))
        reserve = numeric(self.hass, self.setting("reserve_soc_entity"))
        if values is None or soc is None or reserve is None or not 0 <= reserve < soc <= 100:
            limit = self.hass.states.get("number.battery_max_discharge_power")
            if source is None or actual is None or actual < 0:
                reason = "Import sensor unavailable"
            elif source.attributes.get("unit_of_measurement") != "W":
                reason = "Import sensor unit invalid"
            elif values is None:
                reason = "Import discharge number invalid"
            elif soc is None:
                reason = "Import SOC unavailable"
            elif reserve is None:
                reason = "Import reserve unavailable"
            else:
                reason = "Import SOC reserve reached or invalid"
            restored = await self._release_import()
            self.import_status = reason if restored else "Import restore pending"
            self.notify()
            return
        source, actual, current, low, high, step = values
        # Require fresh Modbus reports before making another adjustment.
        stamp = getattr(source, "last_reported", None) or getattr(source, "last_updated", None)
        if stamp is None or (datetime.now(stamp.tzinfo)-stamp).total_seconds() > 15:
            restored = await self._release_import()
            self.import_status = "Import reading stale" if restored else "Import restore pending"
            self.notify()
            return
        if self.import_baseline is not None and current != self.import_last_command:
            # A scene or manual command changed the limit; do not fight it.
            self.import_baseline = self.import_last_command = None
            self.import_since = None
            self.import_direction = 0
            await self.persist()
        target = self.params["import_target"]
        band = self.params["import_dead_band"]
        delay = self.params["import_delay"]
        error = actual-target
        direction = 1 if error > band else -1 if error < -band and self.import_baseline is not None else 0
        baseline = current if self.import_baseline is None else self.import_baseline
        desired = next_limit(actual,target,band,current,baseline,low,high,step) if direction else current
        self.import_step = desired - current
        # Stop at the effective floor/ceiling before starting a delay or
        # waiting for a new sample. No impossible adjustment is displayed.
        if direction and desired == current:
            self.import_direction = 0
            self.import_since = None
            self.import_status = "Import discharge limit reached" if direction > 0 else "Import discharge minimum reached"
            self.notify()
            return
        if not direction:
            self.import_direction = 0
            self.import_since = None
            self.import_status = "Import within limits"
            self.notify()
            return
        if direction != self.import_direction:
            self.import_direction = direction
            self.import_since = now
        if self.import_since is None:
            self.import_since = now
        if now-self.import_since < delay or stamp == self.import_last_sample:
            self.import_status = "Import waiting"
            self.notify()
            return
        self.import_last_sample = stamp
        self.import_since = now
        # Persist ownership before writing; restart can recover the previous limit.
        self.import_baseline = baseline
        self.import_last_command = desired
        await self.persist()
        try:
            await self._write_import_limit(desired)
            self.import_status = "Import compensation active"
        except Exception:
            _LOGGER.exception("Import control write failed")
            self.import_status = "Import command failed"
        self.import_settle_until = now + max(2,delay)
        self.notify()

    def tariff_snapshot(self):
        """Expose the configured schedule independently of scene status."""
        return schedule_snapshot(self)

    def _tariff_now(self):
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo(self.hass.config.time_zone))

    def _tariff_mode(self, when=None):
        when = when or self._tariff_now()
        return "discount" if is_discount_time(when, self.tariff_start, self.tariff_end, self.tariff_days) else "standard"

    async def apply_tariff(self, now=None, force=False):
        """Issue a scene command once per tariff change, never every second."""
        if not self.tariff_enabled:
            self.tariff_status = "Off"
            return True
        if self.forced:
            self.tariff_status = "Paused: Morning Forced Discharge has priority"
            self._tariff_applied_mode = None
            self.notify()
            return True
        desired = self._tariff_mode(now)
        if self._tariff_applied_mode == desired and not force:
            return True
        if not force and self.hass.loop.time() < self._tariff_retry_at:
            return False
        selected = "discount_scene_entity" if desired == "discount" else "scene_entity"
        scene = self.setting(selected)
        state = self.hass.states.get(scene) if scene else None
        if not scene or not scene.startswith("scene.") or state is None or state.state == "unavailable":
            self.tariff_status = (
                "ERROR: select Self-Consumption Mode (no battery discharge) in Configure"
                if desired == "discount" else "ERROR: normal Self-Consumption scene unavailable"
            )
            self._tariff_retry_at = self.hass.loop.time() + 30
            self.notify()
            return False
        if not await self._release_import():
            return False
        try:
            await self.hass.services.async_call(
                "scene", "turn_on", {"entity_id": scene}, blocking=True
            )
        except Exception:
            _LOGGER.exception("Unable to switch Sungrow night tariff mode to %s", desired)
            self.tariff_status = "ERROR: scene activation failed; retry in 30 seconds"
            self._tariff_retry_at = self.hass.loop.time() + 30
            self._scene_until = self.hass.loop.time()+15
            self.notify()
            return False
        self.import_settle_until = self.hass.loop.time() + 2
        self.import_last_sample = None
        self._tariff_applied_mode = desired
        self._tariff_retry_at = 0.0
        self._resume_scene_pending = False
        self.tariff_status = (
            "Discount: no battery discharge scene activated"
            if desired == "discount" else "Standard: max battery discharge scene activated"
        )
        self.notify()
        return True

    async def set_tariff(self, enabled: bool):
        """Tariff mode is independently operable, including when Grid Target is OFF."""
        async with self._tick_lock:
            if enabled and not self.tariff_enabled:
                scene = self.setting("discount_scene_entity")
                state = self.hass.states.get(scene) if scene else None
                if not scene or not scene.startswith("scene.") or state is None or state.state == "unavailable":
                    self.tariff_status = "ERROR: no unique available Self-Consumption Mode (no battery discharge) scene found"
                    self.notify()
                    raise ValueError(self.tariff_status)
            previous = self.tariff_enabled
            self.tariff_enabled = enabled
            await self.persist()
            if enabled:
                self._tariff_applied_mode = None
                await self.apply_tariff(force=True)
            else:
                # Explicit OFF always requests the normal max-discharge
                # self-consumption scene, even if the prior tariff scene was
                # never successfully applied (e.g. after a HA restart).
                # Morning Forced Discharge remains higher priority.
                self._tariff_applied_mode = None
                self.tariff_status = "Off"
                if not self.forced:
                    if not await self._activate_self_consumption():
                        self._resume_scene_pending = True
                        self.tariff_status = "ERROR: normal self-consumption scene unavailable; retry pending"
                    else:
                        self.tariff_status = "Off: max battery discharge scene activated"
            self.notify()

    async def set_tariff_day(self, day: int, enabled: bool):
        """Persist weekday selections and apply tariff schedule at next tick."""
        if not 0 <= day <= 6:
            raise ValueError("Invalid weekday")
        if enabled:
            self.tariff_days.add(day)
        else:
            self.tariff_days.discard(day)
        self.tariff_schedule_changed()
        await self.persist()

    def tariff_schedule_changed(self):
        self._tariff_applied_mode = None
        self._tariff_retry_at = 0.0
        self.tariff_status = "Schedule changed: applying selected mode" if self.tariff_enabled else "Off"
        self.notify()

    async def _activate_self_consumption(self):
        scene = self.setting("scene_entity")
        state = self.hass.states.get(scene) if scene else None
        if not scene or state is None or state.state == "unavailable":
            self.status = "Waiting for Self-Consumption scene"
            return False
        if not await self._release_import():
            return False
        try:
            await self.hass.services.async_call(
                "scene", "turn_on", {"entity_id": scene}, blocking=True
            )
        except Exception:
            _LOGGER.exception("SEM could not restore Self-Consumption scene")
            self.status = "ERROR: Self-Consumption scene failed"
            return False
        self.import_settle_until = self.hass.loop.time() + 2
        self.status = "Grid Target active" if self.enabled else "Stopped"
        return True

    async def start(self):
        async with self._tick_lock:
            await self._start_grid()

    async def _start_grid(self):
        await self._disable_legacy()
        if not self.forced:
            # Respect the active tariff scene rather than resetting it to max
            # discharge when Grid Target is started during discount hours.
            if self.tariff_enabled:
                if not await self.apply_tariff(force=True):
                    raise RuntimeError("Unable to activate selected Night Tariff scene")
            elif not await self._activate_self_consumption():
                raise RuntimeError("Selected Self-Consumption scene is unavailable")
        self.enabled = True
        self._resume_scene_pending = False
        self.exit_requested = False
        self.direction, self.started = 0, None
        if self.forced:
            self.status = "Battery Forced Discharge"
        await self.persist()
        self.notify()

    async def stop(self):
        self._model_cancel += 1
        try:
            async with self._tick_lock:
                await self._stop_grid()
        finally:
            self._model_cancel -= 1

    async def _stop_grid(self):
        self.enabled = False
        self.direction, self.started = 0, None
        self._resume_scene_pending = False
        self.exit_requested = self.forced
        await self.persist()
        if not self.forced:
            await self._release_model("grid_off")
        if self.forced:
            await self.finish_forced()
        if not self.forced:
            self.status = "Stopped"
        self.notify()

    async def resume_after_restore(self):
        """Resume remembered modes after entity parameters and time are restored."""
        await self._disable_legacy()
        if self.forced:
            soc = numeric(self.hass, self.setting("soc_entity"))
            reserve = numeric(self.hass, self.setting("reserve_soc_entity"))
            if (
                not self.enabled or not self.morning_enabled or self.exit_requested
                or soc is None or reserve is None
                or not 0 <= soc <= 100 or not 0 <= reserve <= 100
                or soc <= reserve
            ):
                self.exit_requested = True
                self.morning_status = "Recovery: ending forced discharge (state or SOC unsafe)"
                await self.finish_forced()
                # Keep retrying the fallback until the scene can be called.
            else:
                self.status = "Battery Forced Discharge"
                if self.tariff_enabled:
                    self.tariff_status = "Paused: Morning Forced Discharge has priority"
                self.morning_status = "Resumed: monitoring forced discharge after HA restart"
        elif (self._morning_owner or self._night_owner or self.paired_master
              or self.model_enabled and not self._model_source()):
            # Never reissue a forecast scene on startup. Let verified telemetry
            # and the persisted ownership record drive recovery on the next tick.
            self.status="Waiting for Solar"
        elif self.tariff_enabled:
            # Tariff is independent of Grid Target and resumes after HA restart.
            await self.apply_tariff(force=True)
            self.status = "Grid Target active" if self.enabled else "Stopped"
        elif self.enabled:
            self._resume_scene_pending = True
            await self._resume_self_consumption()
        else:
            self.status = "Stopped"
        if self.model_enabled or self._model_journal:
            if self.forced:
                self._model_state("forced")
            else:
                await self._release_model("waiting" if self.enabled else "grid_off")
        await self.persist()
        self._ready = True
        self.notify()

    async def _resume_self_consumption(self):
        if not self._resume_scene_pending:
            return
        if self.hass.loop.time() < self._resume_retry_at:
            return
        await self._disable_legacy()
        if await self._activate_self_consumption():
            self._resume_scene_pending = False
        else:
            # No rapid retries when Modbus/scene entities are not yet ready.
            self._resume_retry_at = self.hass.loop.time() + 30

    async def begin_forced(self):
        if (self.model_enabled or self._model_journal or self._morning_owner or self._night_owner
                or self._morning_seen==self._tariff_now().date().isoformat()):
            self.morning_status = "blocked_by_model"
            self.notify()
            return
        if not await self._release_import():
            return
        soc = numeric(self.hass, self.setting("soc_entity"))
        reserved = numeric(self.hass, self.setting("reserve_soc_entity"))
        if soc is None or reserved is None:
            self.morning_status = "Cannot start: SOC or backup reserve unavailable"
            self.notify()
            return
        if soc <= self.params["empty_soc"] or soc <= reserved:
            self.morning_status = f"Skipped: SOC {soc:g}%, start threshold {self.params['empty_soc']:g}%, reserve {reserved:g}%"
            self.notify()
            return
        mode = self.setting("forced_scene_entity")
        power = self.setting("forced_power_entity")
        if not mode or not power or not self.hass.states.get(mode) or not self.hass.states.get(power):
            self.morning_status = "Not configured: choose Forced Discharge scene and power number in integration options"
            self.notify()
            return
        self.direction, self.started = 0, None
        try:
            st = self.hass.states.get(power)
            lo = float(st.attributes.get("min", 0))
            hi = float(st.attributes.get("max", 25000))
            value = max(lo, min(hi, self.params["discharge_power"]))
            await self.hass.services.async_call("number", "set_value", {"entity_id": power, "value": value}, blocking=True)
            await self.hass.services.async_call("scene", "turn_on", {"entity_id": mode}, blocking=True)
            self.forced = True
            self.exit_requested = False
            self.last_run_date = datetime.now(__import__("zoneinfo").ZoneInfo(self.hass.config.time_zone)).date()
            self.last_run_time = self.start_time.strftime("%H:%M")
            await self.persist()
            self.status = "Battery Forced Discharge"
            self.morning_status = f"Active: forced discharge at {value:g} W limit"
            self.notify()
        except Exception:
            _LOGGER.exception("Morning forced discharge failed")
            self.status = "Morning discharge command failed"
            self.morning_status = "ERROR: service call failed; inspect HA logs"
            self.notify()

    async def update_forced_power(self, requested):
        """Apply changed discharge power only while forced mode is active."""
        if not self.forced:
            return
        async with self._tick_lock:
            power = self.setting("forced_power_entity")
            st = self.hass.states.get(power) if power else None
            if st is None or not power.startswith("number."):
                self.morning_status = "ERROR: Forced Discharge power entity unavailable"
                self.notify()
                raise ValueError(self.morning_status)
            soc = numeric(self.hass, self.setting("soc_entity"))
            reserve = numeric(self.hass, self.setting("reserve_soc_entity"))
            if soc is None or reserve is None or not 0 <= reserve <= 100 or soc <= reserve:
                self.morning_status = "ERROR: unsafe SOC/reserve; discharge power not changed"
                self.notify()
                raise ValueError(self.morning_status)
            low = float(st.attributes.get("min", 0))
            high = float(st.attributes.get("max", 25000))
            step = float(st.attributes.get("step", 1)) or 1
            if not low <= requested <= high:
                self.morning_status = f"ERROR: requested power outside {low:g}–{high:g} W"
                self.notify()
                raise ValueError(self.morning_status)
            applied = max(low, min(high, low + round((requested - low) / step) * step))
            try:
                await self.hass.services.async_call(
                    "number", "set_value", {"entity_id": power, "value": applied}, blocking=True
                )
            except Exception:
                self.morning_status = "ERROR: failed to update Forced Discharge power"
                self.notify()
                _LOGGER.exception("Failed to change forced discharge limit")
                raise
            self.morning_status = f"Active: forced discharge limit set to {applied:g} W"
            self.notify()

    async def finish_forced(self):
        # The tariff scheduler must decide which self-consumption scene is
        # correct when Morning Forced Discharge finishes.
        intended_tariff = self.tariff_enabled
        target_mode = self._tariff_mode() if intended_tariff else "standard"
        scene = (
            self.setting("discount_scene_entity")
            if intended_tariff and target_mode == "discount"
            else self.setting("scene_entity")
        )
        # Exiting Forced Discharge is safety-critical. If the discount scene
        # disappeared while discharging, first restore the standard scene.
        discount_state = self.hass.states.get(scene) if scene else None
        discount_fallback = False
        if intended_tariff and target_mode == "discount" and (
            not scene or not discount_state
            or discount_state.state in ("unavailable", "unknown")
        ):
            scene = self.setting("scene_entity")
            target_mode = "standard"
            discount_fallback = True
            self.tariff_status = "WARNING: discount scene unavailable; using normal Self-Consumption"
        # Keep flag set if command fails, so the next tick retries safely.
        recovery_state = self.hass.states.get(scene) if scene else None
        if not scene or recovery_state is None or recovery_state.state in ("unavailable", "unknown"):
            self.status = "ERROR: recovery scene unavailable"
            return
        try:
            await self.hass.services.async_call("scene", "turn_on", {"entity_id": scene}, blocking=True)
            self.forced = False
            self.exit_requested = False
            if intended_tariff:
                self._tariff_applied_mode = None if discount_fallback else target_mode
                self.tariff_status = (
                    "WARNING: discount scene missing; standard scene used to exit Forced Discharge"
                    if discount_fallback else
                    "Discount: no battery discharge scene activated"
                    if target_mode == "discount"
                    else "Standard: max battery discharge scene activated"
                )
            await self.persist()
            self.direction, self.started = 0, None
            self.status = "Grid Target active" if self.enabled else "Stopped"
            self.morning_status = "Finished: Self-Consumption restored"
            self.notify()
        except Exception:
            _LOGGER.exception("Cannot exit forced discharge")
            self.status = "ERROR: cannot exit forced discharge"

    async def tick(self, _now):
        if self._tick_lock.locked():
            return
        async with self._tick_lock:
            await self._tick_impl(_now)

    async def _tick_impl(self, _now):
        self._telemetry.observe()
        if not self._ready:
            return
        if not self.enabled and self.forced:
            self.exit_requested = True
            await self.finish_forced()
            return
        if self._resume_scene_pending and not self.forced and not self.tariff_enabled:
            await self._release_model("waiting")
            await self._resume_self_consumption()
            self.notify()
            return
        now = self._tariff_now()
        if self.forced:
            if self.model_enabled:
                self._model_state("forced")
            soc = numeric(self.hass, self.setting("soc_entity"))
            reserved = numeric(self.hass, self.setting("reserve_soc_entity"))
            if self.exit_requested or not self.morning_enabled:
                self.exit_requested = True
                await self.finish_forced()
            elif (
                soc is None or reserved is None
                or not 0 <= soc <= 100 or not 0 <= reserved <= 100
            ):
                self.status = "ERROR: SOC unavailable/invalid; reverting mode"
                self.exit_requested = True
                await self.finish_forced()
            elif soc <= reserved:
                self.exit_requested = True
                await self.finish_forced()
            self.notify()
            return

        # Schedule mode switching is independent of the main Grid Target switch.
        # Morning forced discharge below takes priority if scheduled this minute.
        # Tariff selection happens after the forced-discharge start check.
        scheduled_minute = self.start_time.strftime("%H:%M")
        scheduled_now = now.hour == self.start_time.hour and now.minute == self.start_time.minute
        attempt_key = (now.date(), scheduled_minute)
        already_completed = self.last_run_date == now.date() and self.last_run_time == scheduled_minute
        if (self.model_enabled or self._model_journal or self._morning_owner or self._night_owner
                or self._morning_seen==now.date().isoformat()) and self.morning_enabled:
            self.morning_status = "blocked_by_model"
            if scheduled_now:
                self.last_attempt_minute = attempt_key
        elif self.morning_status == "blocked_by_model":
            self.morning_status = "Not run yet"
            self.notify()
        if self.enabled and self.morning_enabled and scheduled_now and not already_completed and self.last_attempt_minute != attempt_key:
            # Never consume the whole day's scheduled run on a failed attempt.
            # Attempt at most once during each scheduled minute, avoiding
            # hammering the inverter with repeated service calls every second.
            self.last_attempt_minute = attempt_key
            await self.begin_forced()
            if self.forced:
                self.notify()
                return

        if not await self._owner_step(now):
            if self.model_enabled:
                self.direction, self.started = 0, None
                self.status = "Grid Target: paused"
            await self._release_model(self._policy_reason)
            if not self._morning_owner and self.hass.loop.time()>=self._scene_until:
                await self._tick_import()
            self.notify()
            return
        # A saved manual ON must not replay a scene during startup, a lost
        # plan or a telemetry pause. Paired transitions use _night_step,
        # which also handles the return from a model-owned scene.
        paired_or_waiting = self.model_enabled and (
            self._model_source() is None or self.paired_master)
        if self.tariff_enabled and not self._lease and not paired_or_waiting:
            if not await self.apply_tariff(now):
                await self._release_model("tariff")
                self.import_status = "Import waiting for tariff scene"
                if self.hass.loop.time()>=self._scene_until and self.paired_master and not self._resume_scene_pending:
                    await self._tick_import()
                self.notify()
                return
        await self._tick_import()
        if not await self._select_model() or not self.effective_grid:
            return

        export = numeric(self.hass, self.setting("export_entity"))
        charge_entity = self.setting("charge_entity")
        charge = numeric(self.hass, charge_entity)
        if export is None or charge is None:
            self.status = "Waiting for valid export / charging power"
            self.direction, self.started = 0, None
            self.notify()
            return
        target = self.model_target_w if self.model_target_w is not None else self.params["export_target"]
        band = self.params["dead_band"]
        direction = 1 if export > target + band else -1 if export < target - band else 0
        # Do not run or reset a pointless delay when charging is already at
        # the boundary in the requested direction. Re-arm the full delay only
        # after the value leaves that boundary (or the direction reverses).
        charge_state = self.hass.states.get(charge_entity)
        charge_min = float(charge_state.attributes.get("min", 0))
        charge_max = float(charge_state.attributes.get("max", 25000))
        charge_step = float(charge_state.attributes.get("step", 1)) or 1
        finish_probing = False
        gain, delay = self.params["charge_gain"], self.params["delay"]
        if self._surplus:
            gain, delay = self._ramp(charge_step)
            direction, charge_max, finish_probing = self._surplus_step(
                export, charge, charge_min, charge_max, charge_step
            )
            # Hard BMS cuts take priority. A takeover can trim unused headroom
            # after observing actual charging. All normal changes are rate limited.
            idle = self._idle_ceiling(now, charge, charge_min, charge_step)
            if charge > charge_max or idle is not None and idle < charge:
                limit = min(charge_max, idle) if idle is not None else charge_max
                if limit <= self._bms["charge_w"]:
                    try:
                        if await self._adjust_charge(charge_entity, charge, limit, export,
                                                     trim_idle=charge <= charge_max):
                            self._last_adjustment = now
                            self._new_surplus = False
                            self.status = f"Grid Target: charge requested {limit:.0f} W"
                    except Exception:
                        _LOGGER.exception("Cannot apply charge ceiling")
                        self.status = "ERROR: charge adjustment failed"
                self.direction, self.started = 0, None
                self.notify()
                return
        at_limit = (
            (direction > 0 and charge >= charge_max - charge_step / 2)
            or (direction < 0 and charge <= charge_min + charge_step / 2)
        )
        if at_limit:
            self.direction, self.started = 0, None
            self.status = (
                "Grid Target: charge at maximum"
                if direction > 0 else "Grid Target: charge at minimum"
            )
        elif direction != self.direction:
            self.direction, self.started = direction, now if direction else None
        if at_limit:
            pass
        elif direction == 0:
            self.status = "Grid Target: within dead band"
        elif self.started is not None:
            elapsed = (now - self.started).total_seconds()
            if self._surplus and self._last_adjustment is not None:
                elapsed = min(elapsed, (now - self._last_adjustment).total_seconds())
            remaining = max(0, delay - elapsed)
            self.status = f"Grid Target: {'increase' if direction > 0 else 'decrease'} in {remaining:.0f}s"
            if elapsed >= delay:
                lo, hi, step = charge_min, charge_max, charge_step
                desired = max(lo, min(hi, charge + direction * gain))
                desired = max(lo, min(hi, lo + round((desired - lo) / step) * step))
                if desired != charge:
                    try:
                        if not await self._adjust_charge(charge_entity, charge, desired, export):
                            self.notify()
                            return
                        if self._surplus:
                            self._last_adjustment = now
                        if self._surplus and target == self._physical_export_cap and direction > 0:
                            self._last_clip_increase = self.model_revision
                        if finish_probing:
                            self._clip_locked_revision = self.model_revision
                        if self.model_enabled or charge_entity == "number.battery_max_charge_power":
                            self.status = f"Grid Target: charge requested {desired:.0f} W"
                        else:
                            self.status = f"Grid Target: charge set to {desired:.0f} W"
                    except Exception:
                        _LOGGER.exception("Charge power adjustment failed")
                        self.status = "ERROR: charge adjustment failed"
                else:
                    self.status = "Grid Target: charge at limit"
                if self.direction:
                    self.started = now
        self.notify()


async def setup_manager(hass, entry):
    manager = EnergyManager(hass, entry)
    prior = await manager._store.async_load() or {}
    manager._init_model(prior)
    manager._init_owner(prior)
    if prior.get("last_run"):
        try:
            from datetime import date
            manager.last_run_date = date.fromisoformat(prior["last_run"])
        except (ValueError, TypeError):
            pass
    manager.last_run_time = prior.get("last_run_time")
    # Existing v4.0.4 storage holds only forced/last_run. In that case,
    # switch RestoreEntity recovers ON/OFF from the previous HA state.
    manager._saved_enabled = prior.get("enabled") if isinstance(prior.get("enabled"), bool) else None
    manager._saved_morning_enabled = (
        prior.get("morning_enabled") if isinstance(prior.get("morning_enabled"), bool) else None
    )
    manager.enabled = manager._saved_enabled is True
    manager.morning_enabled = manager._saved_morning_enabled is True
    manager._saved_tariff_enabled = (
        prior.get("tariff_enabled") if isinstance(prior.get("tariff_enabled"), bool) else None
    )
    manager.tariff_enabled = manager._saved_tariff_enabled is True
    manager.import_enabled = prior.get("import_enabled") is True
    for key in ("import_baseline", "import_last_command"):
        value = prior.get(key)
        if type(value) in (int,float) and math.isfinite(value) and value >= 0:
            setattr(manager,key,value)
    if manager.import_last_command is None:
        manager.import_baseline = None
    saved_days = prior.get("tariff_days")
    if isinstance(saved_days, list) and all(type(day) is int and 0 <= day <= 6 for day in saved_days):
        manager.tariff_days = set(saved_days)
    manager.forced = prior.get("forced") is True
    manager.exit_requested = prior.get("exit_requested") is True
    # A forced mode must NOT automatically be switched off during setup.
    # Wait until sensors, switches, numbers and scheduled time are restored,
    # then check backup SOC before allowing the forced mode to continue.
    @callback
    def schedule_tick(now):
        hass.async_create_task(manager.tick(now))
    unsub = async_track_time_interval(hass, schedule_tick, timedelta(seconds=1))
    return manager, unsub
