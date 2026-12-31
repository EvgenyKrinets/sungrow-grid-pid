"""Read-only evidence for the standard Sungrow Modbus and template entities."""
from __future__ import annotations

from math import ceil, isfinite

from .model_control import _reading

# Only a known registry pair may use the physical report time. A similarly
# named sensor on another integration cannot renew an arbitrary number.
_NUMBERS = ("battery_reserved_soc_for_backup", "battery_max_charge_power",
            "battery_max_discharge_power", "export_power_limit",
            "battery_forced_charge_discharge_power")
_PAIRS = {"number."+name: "sensor."+name for name in _NUMBERS}
_PAIRS.update({"sensor.import_power":"sensor.export_power_raw",
               "sensor.export_power":"sensor.export_power_raw"})
IDs = {"number."+name: ("template", "uid_"+name) for name in _NUMBERS}
IDs.update({"sensor."+name: ("template", "sg_"+name)
            for name in ("export_power", "import_power")})
IDs.update({"sensor."+name: ("modbus", "sg_"+name) for name in (
    *_NUMBERS, "battery_level", "battery_voltage", "battery_temperature",
    "bms_max_charging_current", "bms_max_discharging_current", "ems_mode_selection_raw",
    "battery_forced_charge_discharge_cmd_raw", "total_battery_charge_from_pv", "total_battery_charge"
)})
IDs["sensor.export_power_raw"] = ("modbus", "sg_battery_export_power_raw")
IDs["sensor.battery_min_soc"] = ("modbus", "uid_sg_battery_min_soc")
_PHYSICAL = tuple(key for key, (platform, _) in IDs.items() if platform=="modbus")
_LABEL = {
    "battery_reserved_soc_for_backup": "reserve", "battery_max_charge_power": "charge",
    "battery_max_discharge_power": "discharge", "export_power_limit": "limit",
    "battery_level": "soc", "battery_voltage": "voltage", "battery_temperature": "temperature",
    "bms_max_charging_current": "bms_charge", "bms_max_discharging_current": "bms_discharge",
    "import_power": "export", "export_power": "export", "export_power_raw": "export",
}


class EvidenceError(ValueError):
    """A measurement cannot authorize a new action."""

    def __init__(self, key, problem, age=None, limit=None):
        self.detail = dict(telemetry_issue=_LABEL.get(key.partition(".")[2],"mode"),
                           telemetry_problem=problem, telemetry_limit=limit,
                           telemetry_age=(ceil(age) if problem=="stale" else int(age))
                           if age is not None and isfinite(age) else None)
        super().__init__(problem)


def _stamp(state):
    stamp = getattr(state, "last_reported", None)
    if getattr(stamp,"tzinfo",None) is None:
        return None
    return stamp.timestamp()


def _missing(state):
    return (state is None or state.state in (None, "", "unknown", "unavailable")
            or state.attributes.get("restored"))


class Telemetry:
    """Sample HA states on SEM's existing tick. Never request a refresh or write."""

    def __init__(self, hass):
        self.states = hass.states
        self.first = {}
        self.latest = {}
        self.registry = None
        self.observe()

    def observe(self):
        # A Modbus sensor can initially publish a restored value. Require a
        # later report. HA mutates last_reported in place, so keep a scalar.
        for key in _PHYSICAL:
            state = self.states.get(key)
            stamp = _stamp(state)
            if _missing(state) or stamp is None:
                self.first.pop(key, None)
                self.latest.pop(key, None)
                continue
            if key not in self.first or stamp < self.latest.get(key, stamp):
                self.first[key] = stamp
            self.latest[key] = stamp

    def _identity(self, key):
        item = self.registry.async_get(key) if self.registry is not None else None
        if (item is None or item.disabled_by is not None
                or (item.platform,item.unique_id)!=IDs[key]):
            raise EvidenceError(key,"unverified")

    def _value(self, key, state, unit):
        if _missing(state):
            raise EvidenceError(key,"unavailable")
        if isinstance(state.state, bool):
            raise EvidenceError(key,"invalid")
        try:
            return _reading(state,unit)
        except (ValueError, TypeError, AttributeError, OverflowError) as err:
            raise EvidenceError(key,"invalid") from err

    def value(self, key, unit, now, limit):
        if key not in IDs:
            # Keep existing, directly bound non-standard entities on their
            # own timestamp. Never guess a substitute by friendly name.
            return _reading(self.states.get(key),unit,now,limit)
        self._identity(key)
        source = _PAIRS.get(key,key)
        state = self.states.get(source)
        if source!=key:
            self._identity(source)
        if _missing(state):
            self.first.pop(source,None)
            raise EvidenceError(key,"unavailable")
        actual = self._value(key,state,unit)
        stamp = _stamp(state)
        if (stamp is None or not isfinite(stamp) or stamp > now.timestamp()
                or stamp < self.latest.get(source, stamp)):
            self.first.pop(source,None)
            raise EvidenceError(key,"invalid")
        age = now.timestamp()-stamp
        if age>limit:
            raise EvidenceError(key,"stale",age,limit)
        # Two reports from one Modbus update can be microseconds apart.
        if source not in self.first or stamp-self.first[source]<1:
            raise EvidenceError(key,"startup",age,limit)
        if source==key:
            return actual
        shadow = self.states.get(key)
        stored = self._value(key,shadow,unit)
        recorded = _stamp(shadow)
        if recorded is None or recorded > now.timestamp():
            raise EvidenceError(key,"invalid")
        if key=="sensor.export_power":
            actual=max(actual,0.)
        elif key=="sensor.import_power":
            actual=max(-actual,0.)
        if stored!=actual:
            raise EvidenceError(key,"mismatch")
        return actual
