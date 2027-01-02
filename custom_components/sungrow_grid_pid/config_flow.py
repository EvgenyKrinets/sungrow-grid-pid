"""Config flow: native entity dropdowns with Sungrow defaults and validation."""
from __future__ import annotations

import math
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers import selector, entity_registry as er

from .telemetry import INPUTS, source_id, invalid_sources

from .const import DOMAIN

DEFAULTS = {
    "export_entity": "sensor.export_power",
    "charge_entity": "number.battery_max_charge_power",
    "scene_entity": "scene.self_consumption_mode_max_battery_discharge",
    "soc_entity": "",
    "reserve_soc_entity": "",
    "forced_scene_entity": "",
    "forced_power_entity": "",
    "discount_scene_entity": "",
}


# Names shown in Sungrow dashboards differ across Modbus integrations.
# Match an existing entity by exact friendly name, never invent an entity ID.
FRIENDLY_DEFAULTS = {
    "soc_entity": ("sensor", "Battery level"),
    "reserve_soc_entity": (("number", "sensor"), "Battery Reserved SoC for Backup"),
    "forced_scene_entity": ("scene", "Battery Forced Discharge"),
    "forced_power_entity": ("number", "Battery forced charge discharge power"),
    "discount_scene_entity": ("scene", "Self-Consumption Mode (no battery discharge)"),
}


def _existing_suggestion(hass, key, values):
    explicit = values.get(key)
    if explicit:
        return explicit  # Existing user choices always win.
    if key in values:  # A deliberately cleared choice stays empty.
        return None
    defaults = {"soc_entity": "sensor.battery_level", "reserve_soc_entity": "number.battery_reserved_soc_for_backup"}
    if key in defaults:
        candidate = source_id(er.async_get(hass), {}, defaults[key])
        state = hass.states.get(candidate)
        if state and state.attributes.get("unit_of_measurement") == "%":
            return candidate
    allowed, label = FRIENDLY_DEFAULTS[key]
    domains = (allowed,) if isinstance(allowed, str) else allowed
    matches = [
        state.entity_id for state in hass.states.async_all()
        if state.entity_id.split(".", 1)[0] in domains
        and str(state.attributes.get("friendly_name", "")).strip().casefold() == label.casefold()
    ]
    # An ambiguous name is not an appropriate automatic default.
    return matches[0] if len(matches) == 1 else None


def schema(values, hass):
    """Build selectors with optional, verified suggestions from existing entities."""
    fields = {
        vol.Required("export_entity", default=values.get("export_entity") or source_id(er.async_get(hass), {}, DEFAULTS["export_entity"])):
            selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor")),
        vol.Required("charge_entity", default=values.get("charge_entity") or source_id(er.async_get(hass), {}, DEFAULTS["charge_entity"])):
            selector.EntitySelector(selector.EntitySelectorConfig(domain="number")),
        vol.Required("scene_entity", default=values.get("scene_entity", DEFAULTS["scene_entity"])):
            selector.EntitySelector(selector.EntitySelectorConfig(domain="scene")),
    }
    for key, domains in (
        ("soc_entity", "sensor"),
        ("reserve_soc_entity", ["number", "sensor"]),
        ("forced_scene_entity", "scene"),
        ("forced_power_entity", "number"),
        ("discount_scene_entity", "scene"),
    ):
        suggestion = _existing_suggestion(hass, key, values)
        marker = vol.Optional(
            key, description={"suggested_value": suggestion}
        ) if suggestion else vol.Optional(key)
        fields[marker] = selector.EntitySelector(
            selector.EntitySelectorConfig(domain=domains)
        )
    fields[vol.Optional("ramp_w_min", default=values.get("ramp_w_min", 200))] = selector.NumberSelector(
        selector.NumberSelectorConfig(min=100, max=1000, step=100, unit_of_measurement="W/min")
    )
    fields[vol.Optional("configure_sources", default=False)] = bool
    return vol.Schema(fields)


def verify(hass, values):
    """Reject wrong domains, absent/unavailable or nonnumeric power entities."""
    errors = {}
    for key, domain in (
        ("export_entity", "sensor"),
        ("charge_entity", "number"),
        ("scene_entity", "scene"),
    ):
        entity = values.get(key, "")
        state = hass.states.get(entity)
        if not entity.startswith(domain + ".") or state is None:
            errors[key] = "entity_not_found"
        elif state.state in ("unknown", "unavailable") and key != "scene_entity":
            errors[key] = "entity_unavailable"
        elif key == "export_entity":
            try:
                if not math.isfinite(float(state.state)):
                    errors[key] = "entity_not_numeric"
            except (ValueError, TypeError):
                errors[key] = "entity_not_numeric"
        elif key == "charge_entity":
            try:
                minimum = float(state.attributes.get("min", 0))
                maximum = float(state.attributes.get("max", 0))
                if not (math.isfinite(minimum) and math.isfinite(maximum) and maximum > minimum):
                    errors[key] = "charge_range"
            except (ValueError, TypeError):
                errors[key] = "charge_range"
    for key, domain in (("soc_entity", "sensor"), ("reserve_soc_entity", ("number", "sensor")), ("forced_scene_entity", "scene"), ("forced_power_entity", "number"), ("discount_scene_entity", "scene")):
        value = values.get(key)
        if value and (not value.startswith(tuple((domain,) if isinstance(domain,str) else domain)[0] + ".") if isinstance(domain,str) else not any(value.startswith(d+".") for d in domain)):
            errors[key] = "entity_not_found"
        elif value and hass.states.get(value) is None:
            errors[key] = "entity_not_found"
    rate = values.get("ramp_w_min", 200)
    if type(rate) not in (float, int) or not 100 <= rate <= 1000 or rate % 100:
        errors["ramp_w_min"] = "invalid_rate"
    return errors


class SourceOptions:
    """Shared optional second screen for install and upgrade. No HA writes."""

    async def _finish_or_select(self, user_input, saved, title):
        self._title = title
        self._values = {**saved, **user_input}
        for key in FRIENDLY_DEFAULTS:
            self._values[key] = user_input.get(key) or ""
        if self._values.get("verified_export_input") != self._values.get("export_entity"):
            self._values.pop("verified_export_input", None)
        if self._values.pop("configure_sources", False):
            return await self.async_step_sources()
        return self.async_create_entry(title=title, data=self._values)

    async def async_step_sources(self, user_input=None):
        registry = er.async_get(self.hass)
        errors = {}
        if user_input is not None:
            updates = {key: user_input.get(key) or "" for key in INPUTS}
            errors = invalid_sources(self.hass.states, {**self._values, **updates})
            if not errors:
                selected = self._values.get("export_entity")
                signed = updates["export_power_raw"]
                if (signed and selected != source_id(registry, {}, "sensor.export_power")
                        and selected != signed):
                    updates["verified_export_input"] = selected
                else:
                    updates["verified_export_input"] = ""
                # Empty overrides resume auto-discovery, including a renamed source.
                for key, (default, _) in INPUTS.items():
                    if updates[key] == source_id(registry, {}, default):
                        updates[key] = ""
                return self.async_create_entry(title=self._title, data={**self._values, **updates})
        fields = {}
        for key, (default, units) in INPUTS.items():
            selected = source_id(registry, self._values, default)
            state = self.hass.states.get(selected)
            if user_input is not None:
                selected = user_input.get(key)
            elif not self._values.get(key) and (
                not state or units and state.attributes.get("unit_of_measurement") not in units
            ):
                selected = None
            marker = (vol.Optional(key, description={"suggested_value": selected})
                      if selected else vol.Optional(key))
            fields[marker] = selector.EntitySelector(
                selector.EntitySelectorConfig(domain=default.partition(".")[0]))
        return self.async_show_form(step_id="sources", data_schema=vol.Schema(fields), errors=errors)


class SungrowGridPidConfigFlow(SourceOptions, config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 4

    async def async_step_user(self, user_input=None):
        if self._async_current_entries():
            return await self.async_step_remove()
        if user_input is not None:
            errors = verify(self.hass, user_input)
            if not errors:
                return await self._finish_or_select(user_input, {}, "Sungrow Energy Manager")
            return self.async_show_form(step_id="user", data_schema=schema(user_input, self.hass), errors=errors)
        return self.async_show_form(step_id="user", data_schema=schema({}, self.hass))

    async def async_step_remove(self, user_input=None):
        if user_input is None:
            return self.async_show_form(step_id="remove", data_schema=vol.Schema({
                vol.Required("confirm", default=False): bool
            }))
        if not user_input.get("confirm"):
            return self.async_abort(reason="removal_cancelled")
        for entry in self._async_current_entries():
            await self.hass.config_entries.async_remove(entry.entry_id)
        return self.async_abort(reason="removed_successfully")

    @staticmethod
    def async_get_options_flow(config_entry):
        return SungrowGridPidOptionsFlow()


class SungrowGridPidOptionsFlow(SourceOptions, config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        if user_input is not None:
            errors = verify(self.hass, user_input)
            if not errors:
                return await self._finish_or_select(user_input, {
                    **self.config_entry.data, **self.config_entry.options
                }, "")
            return self.async_show_form(step_id="init", data_schema=schema(user_input, self.hass), errors=errors)
        return self.async_show_form(step_id="init", data_schema=schema({
            **self.config_entry.data, **self.config_entry.options
        }, self.hass))
