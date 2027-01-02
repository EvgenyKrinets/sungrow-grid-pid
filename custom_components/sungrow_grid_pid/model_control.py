"""Opt-in daily export target for SEM's existing controller.

No forecast can request a service or change a saved parameter. The only
charge settings retained here are the owner's preference and exact undo log.
"""
from __future__ import annotations

from datetime import timedelta
import logging
import math

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)
_ACK_SECONDS = 15


def _finite(value):
    return type(value) in (int, float) and math.isfinite(value)


def _reading(state, unit, now=None, age=None):
    if (state is None or state.attributes.get("restored")
            or state.attributes.get("unit_of_measurement") != unit):
        raise ValueError("Missing reading or incorrect unit")
    if age is not None:
        reported = getattr(state, "last_reported", None) or getattr(state, "last_updated", None)
        if (reported is None or reported.tzinfo is None
                or not 0 <= now.timestamp() - reported.timestamp() <= age):
            raise ValueError("Stale reading")
    value = float(state.state)
    if not math.isfinite(value):
        raise ValueError("Invalid reading")
    return value


def _validate_limit(state, value, *, readback=False):
    """Allow the exact reported maximum only on reads. Writes stay on the min-based grid."""
    metadata = tuple(state.attributes[k] for k in ("min", "max", "step"))
    if any(isinstance(v, bool) for v in metadata):
        raise ValueError("Invalid charging limit metadata")
    lo, hi, step = map(float, metadata)
    if (not all(map(math.isfinite, (lo, hi, step, value))) or not 0 <= lo <= value <= hi
            or not 0 < step <= hi - lo):
        raise ValueError("Invalid charging limit")
    if readback and value == hi:
        return
    if abs(math.remainder(value - lo, step)) > 1e-6:
        raise ValueError("Invalid charging limit")


class ModelControl:
    """The manager serializes transitions, recovery and PID writes on _tick_lock."""

    weather_contract = 2
    weather_hold_seconds = 30
    adaptive_contract = 1
    surplus_contract = 1

    @property
    def surplus_peer(self):
        contract = getattr(self._model_source(), "surplus_contract", None)
        return self.paired_master and type(contract) is int and contract == self.surplus_contract

    def _init_model(self, saved):
        self.model_enabled = saved.get("model_enabled") is True
        self.model_entity_id = None
        self.model_revision = None
        self._accepted_offer = None
        self.restore_blocked = False
        self._adaptive_last = None
        self._adaptive_time = 0.
        self._surplus = False
        self._new_surplus = False
        self._idle_since = None
        self._idle_peak = 0.
        self._last_policy = None
        self._last_peer = None
        self._holding_charge = False
        self._last_adjustment = self._freeze_started = None
        self._charge_hint_w = 0
        self._last_clip_increase = self._clip_locked_revision = None
        self._physical_export_cap = None
        self.model_target_w = self.model_gain = self.model_expires_at = None
        self.model_status = self.model_reason = "waiting" if self.model_enabled else "off"
        self._model_retry = self._model_ack = 0
        self._model_cancel = 0
        self._model_observed_charge = None
        self._model_pause_until = 0
        self._model_journal = None
        record = saved.get("model_journal")
        if (isinstance(record, dict) and record.get("entity_id") == self.setting("charge_entity")
                and all(_finite(record.get(k)) and record[k] >= 0
                        for k in ("baseline", "previous", "command"))):
            self._model_journal = record
            self.model_status = self.model_reason = "restoring"

    def _model_state(self, reason, plan=None):
        status = {
            "off": "off", "manual": "off", "waiting": "waiting", "active": "active",
            "restoring": "restoring", "write_failed": "error",
        }.get(reason, "paused")
        plan = plan or {}
        target = plan.get("target_w")
        if self.model_target_w != target and not (self._surplus and plan.get("objective") == "surplus"):
            self.direction, self.started = 0, None
        if target is None or target == self.params["export_target"] and not self._lease:
            self._model_observed_charge = None
        self.model_status, self.model_reason = status, reason
        self._holding_charge = False
        self._freeze_started = None
        if not self._surplus:
            self._new_surplus = True
        self._surplus = plan.get("objective") == "surplus"
        if self._surplus:
            self._last_policy = self._lease
            self._last_peer = self._model_source()
        else:
            self._last_policy = self._last_peer = self._idle_since = None
        self._charge_hint_w = plan["day"].get("charge_hint_w", 0) if self._surplus else 0
        self.model_target_w = target
        self.model_gain = plan.get("gain")
        self.model_expires_at = plan.get("expires_at")
        # Retention is restricted to an unchanged, already accepted offer.
        self._accepted_offer = self._offer_identity(plan) if plan else None
        revision = plan.get("revision")
        self.model_revision = revision if isinstance(revision, str) and len(revision) == 32 else None

    @staticmethod
    def _offer_identity(plan):
        return tuple(plan.get(k) for k in (
            "source", "date", "revision", "issued_at", "expires_at", "checked_at",
            "target_w", "baseline_w", "reserve_pct", "soc_pct", "gain", "adaptive", "authorized_w",
            "objective",
        )) + (plan.get("day", {}).get("charge_hint_w"),)

    def _model_source(self):
        data = getattr(self.hass, "data", {})
        stations = data.get(DOMAIN)
        sources = data.get("solar_yield_forecast")
        if not isinstance(stations, dict) or not isinstance(sources, dict):
            return None
        if len(stations) != 1 or stations.get(self.entry.entry_id) is not self or len(sources) != 1:
            return None
        key, source = next(iter(sources.items()))
        if getattr(getattr(source, "entry", None), "entry_id", None) != key:
            return None
        return getattr(source, "daily_planner", None)

    def _request_model(self):
        """Let SYF refresh active data or discard its cache on OFF."""
        planner = self._model_source()
        request = getattr(planner, "request_sem_plan", None)
        if callable(request):
            try:
                request()
            except Exception:
                _LOGGER.warning("Daily plan request failed", exc_info=True)

    def _model_input(self):
        if self.forced:
            return "forced", None
        if self.paired_master:
            if not self._lease:
                self._request_model()
                return self._policy_reason, None
            if not self._lease["export"]:
                return "night", None
            _, current = self._policy(self._tariff_now())
            if current!=self._lease:
                return "waiting",None
        if not self.effective_grid:
            return "grid_off", None
        if self.tariff_enabled and not self._lease and self._tariff_applied_mode != self._tariff_mode():
            return "tariff", None
        if self.hass.loop.time() < self._model_pause_until:
            return "write_failed", None
        if not self._ready or self._resume_scene_pending or self._model_cancel:
            return "waiting", None
        planner = self._model_source()
        if not callable(getattr(planner, "sem_plan", None)):
            return "no_source", None
        try:
            request = getattr(planner, "request_sem_plan", None)
            if callable(request):
                request()
            plan = planner.sem_plan(self)
            if plan is None:
                reason = getattr(planner, "control_reason", None)
                if reason == "pending":
                    return "waiting", None
                if reason in ("binding", "battery", "weather", "tariff", "target", "night"):
                    return reason, None
                return "no_plan", None
            now = self._tariff_now()
            source = next(iter(self.hass.data["solar_yield_forecast"]))
            contract = getattr(planner, "weather_contract", 1)
            if (type(contract) is not int or contract not in (1, 2)
                    or not isinstance(plan, dict) or type(plan.get("version")) is not int
                    or plan["version"] != contract):
                return "invalid_plan", None
            cached = contract == 2 and plan.get("mode") == "cached"
            if self.paired_master and (bool(self._lease.get("checking"))!=(plan.get("mode")=="checking")
                    or plan.get("adaptive")!=1
                    or plan.get("authorized_w")!=self._lease["permitted_w"]):
                return "invalid_plan",None
            if cached:
                if not self._valid_cached_source(plan, now, source):
                    return "invalid_plan", None
            elif not self._valid_model_plan(plan, now, source):
                return "invalid_plan", None
        except Exception:
            if self.model_reason != "invalid_plan":
                _LOGGER.warning("SEM rejected daily plan", exc_info=True)
            return "invalid_plan", None
        try:
            if self.paired_master:
                soc=self.telemetry_value(self.setting("soc_entity"),"%",now,600)
                reserve=self.telemetry_value(self.setting("reserve_soc_entity"),"%",now,600)
                self.telemetry_value(self.setting("charge_entity"),"W",now,600)
            else:
                soc = _reading(self.hass.states.get(self.setting("soc_entity")), "%", now, 600)
                reserve = _reading(self.hass.states.get(self.setting("reserve_soc_entity")), "%")
            self._check_model_power(now)
            if not self.paired_master and (cached or plan.get("mode") == "checking" or plan.get("adaptive")):
                _reading(self.hass.states.get(self.setting("charge_entity")), "W", now, 600)
                _reading(self.hass.states.get(self.setting("reserve_soc_entity")), "%", now, 600)
            if not 0 <= reserve <= soc <= 100 or reserve != plan["reserve_pct"]:
                return "telemetry", None
        except (TypeError, ValueError, KeyError, AttributeError, OverflowError):
            return "telemetry", None
        if (plan.get("adaptive") and plan.get("objective") != "surplus"
                and plan["target_w"] != self._adaptive_last):
            if (self._adaptive_last is not None and plan["target_w"] != plan["baseline_w"]
                    and self.hass.loop.time()-self._adaptive_time < 900):
                return "settling", None
        # Release any temporary adjustment through the existing undo path.
        # A cache can only authorize observing the normal baseline, never a new target.
        if cached:
            return "cached", None
        return "active", plan

    def _valid_cached_source(self, signal, now, source):
        checked, end = signal.get("checked_at"), signal.get("valid_until")
        base = signal.get("baseline_w")
        return (
            set(signal) == {"version", "mode", "checked_at", "valid_until", "date",
                            "source", "baseline_w", "reserve_pct"}
            and signal["source"] == source and signal["date"] == now.date().isoformat()
            and _finite(checked) and _finite(end) and checked <= now.timestamp() < end
            and end <= min(checked + 10800, now.timestamp() + 1800)
            and type(base) is int and 0 <= base <= 17000 and base % 100 == 0
            and base == self.params["export_target"] and _finite(signal["reserve_pct"])
        )

    def _valid_model_plan(self, plan, now, source):
        if not isinstance(plan, dict) or not isinstance(plan.get("day"), dict):
            return False
        if not all(_finite(plan.get(k)) for k in (
                "issued_at", "expires_at", "reserve_pct", "soc_pct", "gain")):
            return False
        if plan.get("version") == 2:
            checked = plan.get("checked_at")
            if not _finite(checked) or checked > plan["issued_at"]:
                return False
            due = checked + 3600
            hold = self.weather_hold_seconds if getattr(
                self._model_source(), "weather_hold_seconds", None) == self.weather_hold_seconds else 0
            if plan["issued_at"] >= due or plan["expires_at"] > due + hold:
                return False
            if plan.get("mode") == "checking":
                if (not hold or not due <= now.timestamp() < due + hold
                        or self.model_status != "active" or not self.model_revision
                        or self._offer_identity(plan) != self._accepted_offer):
                    return False
            elif plan.get("mode") != "fresh" or now.timestamp() >= due:
                return False
        elif "mode" in plan or "checked_at" in plan:
            return False
        target, baseline = plan.get("target_w"), plan.get("baseline_w")
        day = plan["day"]
        surplus = plan.get("objective") == "surplus"
        if "objective" in plan:
            hint = day.get("charge_hint_w", 0)
            if (not surplus or not self.surplus_peer or plan.get("adaptive") != 1
                    or type(hint) is not int or not 0 <= hint <= 1000000):
                return False
        if "adaptive" in plan or "authorized_w" in plan:
            cap = plan.get("authorized_w")
            revision = plan.get("revision")
            if (not isinstance(revision,str) or len(revision)!=32
                    or any(c not in "0123456789abcdef" for c in revision)
                    or day.get("sell") is not False or day.get("morning_slots") != []
                    or day.get("grid_kwh") != 0 or day.get("morning_kwh") != 0
                    or plan.get("version") != 2 or type(plan.get("adaptive")) is not int
                    or plan["adaptive"] != 1 or type(cap) is not int or cap <= 0
                    or type(target) is not int or type(baseline) is not int or target>cap
                    or not surplus and baseline>cap
                    or self.setting("export_entity") != self.source_id("sensor.export_power")):
                return False
            enabled = self.hass.states.get(self.source_id("switch.export_power_limit"))
            if not enabled or enabled.attributes.get("restored") or enabled.state != "on":
                return False
            try:
                measured = (self.telemetry_value("sensor.export_power_limit", "W", now, 600)
                            if self.paired_master else
                            _reading(self.hass.states.get(self.source_id("sensor.export_power_limit")), "W", now, 600))
                setting = _reading(self.hass.states.get(self.source_id("number.export_power_limit")), "W")
            except (TypeError, ValueError, AttributeError, OverflowError):
                return False
            if measured < cap or measured != setting or day.get("hold") is not self.effective_night:
                return False
        midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
        return (
            type(plan.get("version")) is int and plan["version"] in (1, 2)
            and plan.get("source") == source and plan.get("date") == now.date().isoformat()
            and midnight.timestamp() <= plan["issued_at"] <= now.timestamp() < plan["expires_at"]
            and plan["expires_at"] <= min(plan["issued_at"] + 1800, (midnight + timedelta(days=1)).timestamp())
            and 0 <= plan["reserve_pct"] <= plan["soc_pct"] <= 100
            and all(type(v) is int and 0 <= v <= 17000 and v % 100 == 0 for v in (target, baseline))
            and baseline == self.params["export_target"]
            # A sunset SOC target may cost more than leaving the manual setting.
            and (surplus or plan["gain"] >= 0 and (target == baseline or plan["gain"] > 0))
            and day.get("target_w", target) == target and day.get("baseline_w", baseline) == baseline
            and day.get("date", plan["date"]) == plan["date"]
            and not any(day.get(k) for k in ("sell", "morning_kwh", "morning_slots", "grid_kwh"))
        )

    def _model_charge(self):
        entity = self.setting("charge_entity")
        if not entity.startswith("number.") or entity.startswith("number.sem_") or entity in (
                self.setting("forced_power_entity"), self.setting("reserve_soc_entity"),
                "number.battery_max_discharge_power"):
            raise ValueError("Invalid charge entity")
        state = self.hass.states.get(entity)
        # Includes recovery before Solar is loaded and after the model is off.
        value = (self.telemetry_value(entity, "W", self._tariff_now(), 600)
                 if entity == self.source_id("number.battery_max_charge_power") else _reading(state, "W"))
        _validate_limit(state, value, readback=True)
        return value

    def _check_model_power(self, now):
        entity=self.setting("export_entity")
        export = (self.telemetry_value(entity,"W",now,30) if self.paired_master
                  else _reading(self.hass.states.get(entity), "W", now, 30))
        if export < 0:
            raise ValueError("Expected non-negative export")
        return export, self._model_charge()

    async def set_model(self, enabled, reason="off"):
        """Record owner intent. OFF also fences a pending write before it is sent."""
        if not enabled:
            self._model_cancel += 1
        try:
            async with self._tick_lock:
                if enabled == self.model_enabled and (enabled or not self._model_journal):
                    return
                if self.model_enabled and not enabled:
                    now = self._tariff_now()
                    if (now.hour, now.minute) == (self.start_time.hour, self.start_time.minute):
                        self.last_attempt_minute = (now.date(), self.start_time.strftime("%H:%M"))
                self.model_enabled = enabled
                if not enabled:
                    self._model_state("restoring" if self._model_journal else reason)
                try:
                    await self.persist()
                except Exception:
                    # Never activate an undurable ON or retain an old target on OFF.
                    self.model_enabled = False
                    self._model_state("write_failed")
                    self.notify()
                    raise
                if enabled:
                    if not self._model_journal:
                        self._model_state("forced" if self.forced else "waiting" if self.enabled else "grid_off")
                        if (self.enabled or self.paired_master) and not self.forced:
                            self._request_model()
                else:
                    self._request_model()
                    await self._release_model(reason)
                    self._lease=None
                    if self._morning_owner or self._night_owner:
                        await self._owner_step(self._tariff_now())
                self.notify()
        finally:
            if not enabled:
                self._model_cancel -= 1

    async def _release_model(self, reason):
        """Restore only the bound charge limit, with readback and delayed retries."""
        if not self.model_enabled and reason != "manual":
            reason = "off"
        record = self._model_journal
        if not record:
            self._model_state(reason)
            return True
        failed = self.model_status == "error"
        self._model_state("restoring")
        now = self.hass.loop.time()
        try:
            entity = record["entity_id"]
            if entity != self.setting("charge_entity"):
                raise ValueError("Binding changed")
            current = self._model_charge()
            if current != record["command"] and current == record["previous"] and now < self._model_ack:
                return False  # The last device write may still arrive.
            if current != record["baseline"]:
                if current == record["command"] or (self._model_ack and current == record["previous"]):
                    self._model_ack = 0
                    _validate_limit(self.hass.states.get(entity), record["baseline"])
                    if now < self._model_retry:
                        if failed:
                            self._model_state("write_failed")
                        return False
                    self._model_retry = now + _ACK_SECONDS
                    await self._write_charge(entity, record["baseline"])
                    if self._model_charge() != record["baseline"]:
                        return False
                else:
                    self.model_enabled, reason = False, "manual"
        except Exception:
            self._model_state("write_failed")
            if now >= self._model_retry:
                _LOGGER.warning("Cannot verify model limit recovery", exc_info=True)
                self._model_retry = now + _ACK_SECONDS
            return False
        self._model_journal = None
        self._model_retry = self._model_ack = 0
        self._model_state(reason)
        await self.persist()
        return True

    async def _manual_model_override(self):
        """The charge limit now belongs to the owner. Never undo that change."""
        self.model_enabled = False
        self._lease = None
        self._model_journal = None
        self._model_retry = self._model_ack = 0
        self._model_state("manual")
        self._request_model()
        await self.persist()
        self.notify()

    def _restorable(self, entity, value):
        """An off-grid readback alone proves no device write or exact undo."""
        try:
            _validate_limit(self.hass.states.get(entity), value)
        except (ValueError, TypeError, KeyError, AttributeError, OverflowError):
            return False
        return True

    def _block_charge_adjustment(self):
        self.restore_blocked = True
        self.direction, self.started = 0, None
        self.status = "Charge unchanged: exact restore unverified"
        if self.model_status == "active":
            self._model_state("restore_unverified")
        self.notify()
        return False

    def _pending_surplus(self, reason):
        """Freeze a confirmed command briefly while Solar computes a replacement.

        A hold never extends a lease, starts a scene, or authorizes a write.
        Ordinary withdrawal, OFF, a bad reading or changed binding still wins.
        """
        p, peer = self._last_policy, self._model_source()
        if (not self._surplus or not self.surplus_peer or not p or peer is not self._last_peer
                or self.model_status != "active"
                or self.forced or self._model_cancel or not self._ready or self._resume_scene_pending
                or self._morning_owner or self._night_owner or self._owner_restarting
                or self.hass.loop.time() < self._model_pause_until):
            return False
        now = self._tariff_now()
        try:
            t = now.timestamp()
            record = self._model_journal
            if self._freeze_started is None:
                self._freeze_started = t
            if not record:
                if reason == "telemetry" or self._model_observed_charge is None:
                    return False
                record = dict(command=self._model_observed_charge, entity_id=self.setting("charge_entity"))
            if not (0 <= t-self._freeze_started < 30 and p["export"] and p["window"] == self._window_id(now)
                    and p["issued"] <= t < min(p["expires"], self.model_expires_at, p["checked"]+3600)
                    and record["entity_id"] == self.setting("charge_entity")):
                return False
            disagreement = (reason == "telemetry"
                            and self._telemetry_error.get("telemetry_issue") == "export"
                            and self._telemetry_error.get("telemetry_problem") == "mismatch")
            if disagreement:
                if t-self._freeze_started >= 5 or self._model_charge() != record["command"]:
                    return False
                self._read("sensor.export_power_raw", "W", now)
            elif reason == "telemetry":
                # During a number write the independent Modbus readback may lag.
                # Never accept an unexpected value as an acknowledgement.
                if (self.hass.loop.time() >= self._model_ack
                        or self._telemetry_error.get("telemetry_issue") != "charge"
                        or self._telemetry_error.get("telemetry_problem") != "mismatch"):
                    return False
                command = _reading(self.hass.states.get(record["entity_id"]), "W")
                raw = self._read("sensor.battery_max_charge_power", "W", now)
                if {raw, command} != {record["command"], record["previous"]}:
                    return False
            elif reason in ("no_plan", "waiting"):
                if (not peer.surplus_refresh_pending(self)
                        or self._model_charge() != record["command"]):
                    return False
            else:
                return False
            enabled = self.hass.states.get(self.source_id("switch.export_power_limit"))
            return (enabled is not None and enabled.state == "on" and not enabled.attributes.get("restored")
                    and self._read("number.export_power_limit", "W", now) >= p["permitted_w"]
                    and (disagreement or self._read(self.setting("export_entity"), "W", now) >= 0)
                    and p["floor"] <= self._read(self.setting("soc_entity"), "%", now) <= 100
                    and self._read(self.setting("reserve_soc_entity"), "%", now) == p["reserve"]
                    and self._limits(now)["charge_w"] >= record["command"])
        except (ValueError, KeyError, TypeError, AttributeError, OverflowError):
            return False

    async def _select_model(self):
        """Return False while a device command is unresolved or telemetry unsafe."""
        record = self._model_journal
        self.restore_blocked = False
        if record and (not self.model_enabled or self.model_status != "active"):
            await self._release_model("waiting")
            self.notify()
            return False
        if not self.model_enabled:
            return True
        reason, plan = self._model_input()
        if not plan and self._pending_surplus(reason):
            self._holding_charge = True
            self.direction, self.started = 0, None
            self.status = "Grid Target: waiting for confirmation"
            self.notify()
            return False
        if not plan or record and plan["target_w"] == plan["baseline_w"] and not self.paired_master:
            await self._release_model(reason if not plan else "waiting")
            if (record or not self.effective_grid or self._lease or self.paired_master
                    or self._model_source() is None):
                # No implicit daytime PID while the paired planner is waiting
                # for a sample, outside daylight, restarting or disconnected.
                self.status = "Grid Target: paused"
                self.direction, self.started = 0, None
                self.notify()
                return False
            try:
                _, current = self._check_model_power(self._tariff_now())
                if not self._restorable(self.setting("charge_entity"), current):
                    return self._block_charge_adjustment()
            except (TypeError, ValueError, KeyError, AttributeError, OverflowError):
                self.direction, self.started = 0, None
                self.notify()
                return False
            self.notify()
            return True
        current = self._model_charge()
        if record:
            if current != record["command"]:
                if current == record["previous"] and self.hass.loop.time() < self._model_ack:
                    return False
                if current == record["previous"] and self._model_ack:
                    self._model_state("write_failed")
                else:
                    await self._manual_model_override()
                    return False
                self.notify()
                return False
            self._model_ack = 0
        elif self._model_observed_charge is not None and current != self._model_observed_charge:
            # Owner intervention during the PID delay also takes priority.
            await self._manual_model_override()
            return False
        if not record and not self._restorable(self.setting("charge_entity"), current):
            self._model_state("restore_unverified")
            return self._block_charge_adjustment()
        if plan.get("mode") == "checking":
            # No PID step, delay carry-over, new ownership or lease during the hold.
            self.direction, self.started = 0, None
            self.status = "Grid Target: checking weather"
            self.notify()
            return False
        if plan.get("adaptive") and plan["target_w"] != self._adaptive_last:
            self._adaptive_last = plan["target_w"]
            self._adaptive_time = self.hass.loop.time()
        self._model_observed_charge = current
        self._model_state("active", plan)
        return True

    async def _write_charge(self, entity, value):
        await self.hass.services.async_call(
            "number", "set_value", {"entity_id": entity, "value": value}, blocking=True
        )

    def _ramp(self, step):
        # One device-aligned increment, no catch-up bursts after a delay.
        delta = max(1, math.floor(100 / step + 1e-9)) * step
        return delta, max(10., 60 * delta / self.ramp_w_min)

    def _charge_feedback(self):
        """Optional, positive charging power. Never authorize more power with it."""
        state = self.hass.states.get(self.source_id("sensor.battery_charging_power"))
        try:
            unit = state.attributes["unit_of_measurement"]
            value = _reading(state, unit) * {"W": 1., "kW": 1000.}[unit]
            if not isinstance(state.state, bool) and value >= 0:
                return value
        except (KeyError, AttributeError, TypeError, ValueError, OverflowError):
            pass
        return None

    def _idle_ceiling(self, now, charge, low, step):
        # A high manual overnight *limit* can hide almost zero actual charging.
        # Trim only spare allowance on takeover, never a running 10 kW load.
        if not self._new_surplus:
            return None
        actual = self._charge_feedback()
        if actual is None or charge - actual <= max(200, step):
            self._idle_since = None
            self._new_surplus = False
            return None
        if self._idle_since is None:
            self._idle_since, self._idle_peak = now, actual
        self._idle_peak = max(self._idle_peak, actual)
        if (now - self._idle_since).total_seconds() < 5:
            return None
        return min(charge, low + max(0, math.ceil((self._idle_peak-low)/step)) * step)

    def _surplus_step(self, export, charge, low, high, step):
        """Keep both ends of the export range reachable with a nonzero dead band."""
        target = self.model_target_w
        physical = self._physical_export_cap
        band = min(self.params["dead_band"], 75., target / 2)
        upper_band = min(band, (physical - target) / 2)
        direction = 1 if export > target + upper_band else -1 if export < target - band else 0

        def on_grid(value):
            return low + math.floor((value - low) / step + 1e-9) * step

        # A high previous charge limit must not block a downward step when
        # the BMS has since reduced its allowable current.
        ceiling = on_grid(min(high, self._bms["charge_w"]))
        if ceiling < low:
            return 0, low, False
        if charge > ceiling:
            return -1, ceiling, False
        if self._lease["soc"] >= 100:
            return -1, ceiling, False
        finish_probing = False
        meter_tolerance = min(step / 2, 50., band)
        if target == physical and export >= physical - meter_tolerance and self._lease["soc"] < 100:
            # At the hardware limit the meter cannot reveal clipped production.
            # Open up to the predicted charge, then try at most one additional
            # step per revision. No repeated ramp on a flat meter reading.
            hint = max(low, on_grid(self._charge_hint_w))
            if self._clip_locked_revision == self.model_revision:
                direction = 0
            elif charge < hint:
                ceiling = min(ceiling, hint)
                direction = 1
            elif charge == hint:
                direction, finish_probing = 1, True
            else:
                direction = 0
        elif direction < 0 and target == physical and self._last_clip_increase == self.model_revision:
            # Forecast overshot the available surplus. After correcting down,
            # don't retry the same failed increase with an unchanged forecast.
            finish_probing = True
        elif direction > 0 and export < physical:
            # Don't take a full step past a small positive export target.
            ceiling = min(ceiling, on_grid(charge + max(step, export - target)))
        return direction, ceiling, finish_probing

    async def _adjust_charge(self, entity, charge, desired, export, *, trim_idle=False):
        """Single existing PID write path. Journal only temporary adjustments."""
        target = self.model_target_w
        if self.model_enabled and (self.paired_master or self._model_source() is None):
            if (target is None or not self._lease or not self._lease.get("export")
                    or self._lease.get("night_only") or self._policy_reason!="verified"):
                return False
        before = self._model_journal
        baseline = before["baseline"] if before else charge
        if self.model_enabled:
            # A readable maximum must not unlock a fallback write or become
            # the undo value of a temporary adjustment we cannot restore.
            if not self._restorable(entity, baseline):
                return self._block_charge_adjustment()
            if self.setting("charge_entity") != entity or self._model_charge() != charge:
                return False
        if self._lease and (not self.paired_master or not self._bms or desired>self._bms["charge_w"]):
            return False
        if target is None or target == self.params["export_target"] and not self._lease:
            if self.model_enabled:
                _validate_limit(self.hass.states.get(entity), desired)
            await self._write_charge(entity, desired)
            return True
        _validate_limit(self.hass.states.get(entity), desired)
        self._model_journal = {
            "entity_id": entity, "baseline": baseline,
            "previous": charge, "command": desired,
        }
        try:
            try:
                await self.persist()
            except Exception:
                self._model_journal = before
                raise
            # The store write yields. Check the proposal and readings again.
            reason, plan = self._model_input()
            if plan and self._model_charge() != charge:
                await self._manual_model_override()
                return False
            feedback = self._charge_feedback() if trim_idle else None
            if (not plan or plan.get("mode") == "checking"
                    or trim_idle and (feedback is None or feedback > desired)
                    or self._offer_identity(plan) != self._accepted_offer
                    or plan["target_w"] != target or self._model_cancel
                    or self.setting("charge_entity") != entity
                    or self._check_model_power(self._tariff_now()) != (export, charge)):
                self._model_journal = before
                await self.persist()
                if (self._surplus and not self._model_cancel and self.surplus_peer
                        and self.setting("charge_entity") == entity
                        and (plan or reason == "waiting" or self._pending_surplus(reason))):
                    # A newer sample/offer invalidates this prospective step only.
                    # The previous confirmed command is still journalled.
                    self.direction, self.started = 0, None
                    return False
                await self._release_model(reason if not plan else "waiting")
                return False
            if (not self._restorable(entity, baseline)
                    or self._lease and (not self._bms or desired>self._bms["charge_w"])):
                # A metadata change during Store.save cannot create ownership.
                self._model_journal = before
                await self.persist()
                return self._block_charge_adjustment()
            _validate_limit(self.hass.states.get(entity), desired)
            try:
                await self._write_charge(entity, desired)
            finally:
                self._model_ack = self.hass.loop.time() + _ACK_SECONDS
            # Wait for the next tick if the number updated before Modbus.
            try:
                if self._model_charge() == desired:
                    self._model_ack = 0
            except ValueError:
                pass
            return True
        except Exception:
            self._model_pause_until = self.hass.loop.time() + 30
            self._model_state("write_failed")
            raise
