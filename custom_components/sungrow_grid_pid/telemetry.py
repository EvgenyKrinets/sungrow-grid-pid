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


# Additional read-only sources. A standard installation needs no overrides.
# The keys are also used by the native config and options flows.
INPUTS = {
    "battery_charging_power": ("sensor.battery_charging_power", ("W", "kW")),
    "battery_temperature": ("sensor.battery_temperature", ("°C",)),
    "battery_voltage": ("sensor.battery_voltage", ("V",)),
    "bms_max_charging_current": ("sensor.bms_max_charging_current", ("A",)),
    "bms_max_discharging_current": ("sensor.bms_max_discharging_current", ("A",)),
    "export_power_raw": ("sensor.export_power_raw", ("W",)),
    "charge_readback": ("sensor.battery_max_charge_power", ("W",)),
    "reserve_readback": ("sensor.battery_reserved_soc_for_backup", ("%",)),
    "export_limit_enabled": ("switch.export_power_limit", ()),
    "export_limit_number": ("number.export_power_limit", ("W",)),
    "export_limit_readback": ("sensor.export_power_limit", ("W",)),
    "discharge_readback": ("sensor.battery_max_discharge_power", ("W",)),
    "ems_mode_selection_raw": ("sensor.ems_mode_selection_raw", (None,)),
    "forced_command_raw": ("sensor.battery_forced_charge_discharge_cmd_raw", (None,)),
    "battery_min_soc": ("sensor.battery_min_soc", ("%",)),
    "forced_readback": ("sensor.battery_forced_charge_discharge_power", ("W",)),
    "total_battery_charge_from_pv": ("sensor.total_battery_charge_from_pv", ("kWh",)),
    "total_battery_charge": ("sensor.total_battery_charge", ("kWh",)),
}
ROLE = {default: field for field, (default, units) in INPUTS.items()}


def source_id(registry, options, key):
    """Use an explicit source first, then the unique Sungrow registration."""
    if key == "sensor.export_power" and options.get("verified_export_input") == options.get("export_entity"):
        if options.get("verified_export_input"):
            return options["verified_export_input"]
    selected = options.get(ROLE.get(key))
    if selected:
        return selected
    lookup = getattr(registry, "async_get_entity_id", None)
    if lookup and key in IDs:
        return lookup(key.partition(".")[0], *IDs[key]) or key
    return key


def invalid_sources(states, values):
    errors, seen = {}, {}
    for field, (default, units) in INPUTS.items():
        selected = values.get(field)
        if not selected:
            continue
        state = states.get(selected)
        if selected in seen:
            errors[seen[selected]] = errors[field] = "duplicate_source"
        elif selected in (values.get("export_entity"), values.get("charge_entity"),
                          values.get("forced_power_entity"), values.get("soc_entity")):
            errors[field] = "duplicate_source"
        elif selected in ROLE and ROLE[selected] != field:
            errors[field] = "wrong_source"
        elif not selected.startswith(default.partition(".")[0] + ".") or state is None:
            errors[field] = "entity_not_found"
        elif units and state.attributes.get("unit_of_measurement") not in units:
            errors[field] = "wrong_unit"
        seen[selected] = field
    return errors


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

    def __init__(self, hass, options=None):
        self.options = options or {}
        self.states = hass.states
        self.first = {}
        self.latest = {}
        self.registry = None
        self.observe()

    def source_id(self, key):
        return source_id(self.registry, self.options, key)

    def observe(self):
        # A Modbus sensor can initially publish a restored value. Require a
        # later report. HA mutates last_reported in place, so keep a scalar.
        for key in _PHYSICAL:
            state = self.states.get(self.source_id(key))
            stamp = _stamp(state)
            if _missing(state) or stamp is None:
                self.first.pop(key, None)
                self.latest.pop(key, None)
                continue
            if key not in self.first or stamp < self.latest.get(key, stamp):
                self.first[key] = stamp
            self.latest[key] = stamp

    def _identity(self, key):
        entity = self.source_id(key)
        item = self.registry.async_get(entity) if self.registry is not None else None
        # Only an explicitly selected, distinct registered read-only input
        # may replace a stock source. Never infer an actuator from a name.
        custom = entity != key and (key in ROLE and self.options.get(ROLE[key]) == entity
                or key == "sensor.export_power" and self.options.get("verified_export_input") == entity)
        if custom and item:
            # A renamed known register must retain its original role.
            for original, uid in IDs.items():
                if (item.platform, item.unique_id) == uid and original != key:
                    raise EvidenceError(key, "unverified")
            control = self.registry.async_get(self.options.get("charge_entity")) if self.options.get("charge_entity") else None
            bound = getattr(control, "device_id", None)
            if bound and getattr(item, "device_id", None) not in (None, bound):
                raise EvidenceError(key, "unverified")
        if (item is None or item.disabled_by is not None
                or not custom and (item.platform,item.unique_id)!=IDs[key]):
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
        """A paired planner reads current values without waiting for a new poll.

        With limit=None, keep the same device, units and independent readbacks.
        Legacy readers and recovery can still request timestamp verification.
        """
        if key == self.options.get("verified_export_input") and key and key == self.options.get("export_entity"):
            key = "sensor.export_power"
        if key not in IDs:
            # Preserve identity checks on registry-renamed Sungrow entities.
            item = self.registry.async_get(key) if self.registry is not None else None
            if item:
                key = next((k for k, uid in IDs.items() if uid == (item.platform, item.unique_id)
                            and self.source_id(k) == key), key)
        if key not in IDs:
            if limit is None:
                return self._value(key,self.states.get(key),unit)
            return _reading(self.states.get(key),unit,now,limit)
        self._identity(key)
        source = _PAIRS.get(key,key)
        if key == "sensor.export_power" and self.source_id(key) == self.source_id(source):
            raise EvidenceError(key, "unverified")
        state = self.states.get(self.source_id(source))
        if source!=key:
            self._identity(source)
        if _missing(state):
            self.first.pop(source,None)
            raise EvidenceError(key,"unavailable")
        actual = self._value(key,state,unit)
        if limit is not None:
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
        shadow = self.states.get(self.source_id(key))
        stored = self._value(key,shadow,unit)
        if limit is not None:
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
