"""Low-frequency historical snapshot of Sungrow battery charge command."""
from __future__ import annotations

from datetime import timedelta

from homeassistant.components.sensor import SensorEntity
from homeassistant.core import callback
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.restore_state import RestoreEntity

from .const import DOMAIN

HISTORY_ENTITY_ID = "sensor.sungrow_pid_charge_history"


class ChargeHistorySensor(SensorEntity, RestoreEntity):
    _attr_name = "Sungrow PID Charge History"
    _attr_unique_id = "sungrow_grid_pid_charge_history"
    _attr_native_unit_of_measurement = "W"
    _attr_icon = "mdi:battery-charging"
    _attr_should_poll = False
    _attr_state_class = "measurement"
    _attr_entity_id = HISTORY_ENTITY_ID

    def __init__(self, hass, source: str) -> None:
        self._hass = hass
        self._source = source
        self.entity_id = HISTORY_ENTITY_ID
        self._attr_native_value = None

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        old = await self.async_get_last_state()
        if old and old.state not in ("unknown", "unavailable"):
            try:
                self._attr_native_value = float(old.state)
            except (ValueError, TypeError):
                pass
        self._sample(None)
        self.async_on_remove(
            async_track_time_interval(self.hass, self._sample, timedelta(seconds=10))
        )

    @callback
    def _sample(self, _now) -> None:
        source = self._hass.states.get(self._source)
        if source is None or source.state in ("unknown", "unavailable"):
            return
        try:
            value = float(source.state)
        except (TypeError, ValueError):
            return
        # Recorder stores state changes, not repeated writes of the same value.
        if value != self._attr_native_value:
            self._attr_native_value = value
            self.async_write_ha_state()


class ManagerStatusSensor(SensorEntity):
    """Native diagnostic status of the step controller."""

    _attr_name = "SEM Manager Status"
    _attr_unique_id = "sungrow_energy_manager_status"
    _attr_should_poll = False
    _attr_icon = "mdi:information-outline"

    def __init__(self, manager):
        self.manager = manager
        self.entity_id = "sensor.sem_manager_status"

    @property
    def native_value(self):
        return self.manager.status

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.manager.add_listener(self._notify)

    @callback
    def _notify(self):
        self.async_write_ha_state()


class ActiveExportTarget(SensorEntity):
    """Record the accepted automatic target separately from the manual number."""

    _attr_name = "SEM Active Export Target"
    _attr_unique_id = "sungrow_energy_manager_active_export_target"
    _attr_native_unit_of_measurement = "W"
    _attr_should_poll = False
    _attr_icon = "mdi:transmission-tower-export"

    def __init__(self, manager):
        self.entity_id = "sensor.sem_active_export_target"
        self.manager = manager
        self._last = None

    @property
    def native_value(self):
        m = self.manager
        if (m.model_enabled and m.model_status == "active" and not m._holding_charge
                and m.model_expires_at and m._tariff_now().timestamp() < m.model_expires_at):
            return m.model_target_w
        return None

    @property
    def extra_state_attributes(self):
        m = self.manager
        return {"reason": "holding" if m._holding_charge else m.model_reason,
                "policy": m._policy_reason, "ramp_w_min": m.ramp_w_min if m._surplus else None,
                "charging_power": m.source_id("sensor.battery_charging_power"),
                "feedback_available": m._charge_feedback() is not None,
                "telemetry_issue": m._telemetry_error.get("telemetry_issue") if m._policy_reason=="telemetry" else None}

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.manager.add_listener(self._notify)
        self.async_on_remove(lambda: self.manager.listeners.remove(self._notify))

    @callback
    def _notify(self):
        current = self.native_value, self.extra_state_attributes
        if current != self._last:
            self._last = current
            self.async_write_ha_state()


class MorningDischargeStatusSensor(SensorEntity):
    _attr_name = "SEM Morning Discharge Status"
    _attr_unique_id = "sungrow_energy_manager_morning_status"
    _attr_should_poll = False
    _attr_icon = "mdi:battery-clock-outline"

    def __init__(self, manager):
        self.manager = manager
        self.entity_id = "sensor.sem_morning_discharge_status"

    @property
    def native_value(self):
        return self.manager.morning_status

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.manager.add_listener(self._notify)

    @callback
    def _notify(self):
        self.async_write_ha_state()


class NightTariffStatusSensor(SensorEntity):
    _attr_name = "SEM Night Tariff Status"
    _attr_unique_id = "sungrow_energy_manager_tariff_status"
    _attr_should_poll = False
    _attr_icon = "mdi:transmission-tower"

    def __init__(self, manager):
        self.manager = manager
        self.entity_id = "sensor.sem_night_tariff_status"

    @property
    def native_value(self):
        return self.manager.tariff_status

    @property
    def extra_state_attributes(self):
        return self.manager.tariff_snapshot()

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.manager.add_listener(self._notify)

    @callback
    def _notify(self):
        self.async_write_ha_state()


class ImportSensor(SensorEntity):
    _attr_should_poll = False

    def __init__(self, manager, step=False):
        self.manager, self.step = manager, step
        self._attr_name = "SEM Import Discharge Step" if step else "SEM Import Status"
        self._attr_unique_id = "sungrow_energy_manager_import_step" if step else "sungrow_energy_manager_import_status"
        self.entity_id = "sensor.sem_import_discharge_step" if step else "sensor.sem_import_status"
        if step:
            self._attr_native_unit_of_measurement = "W"
            self._attr_state_class = "measurement"

    @property
    def native_value(self):
        return self.manager.import_step if self.step else self.manager.import_status

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.manager.add_listener(self.async_write_ha_state)
        self.async_on_remove(lambda: self.manager.listeners.remove(self.async_write_ha_state))


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    charge = entry.options.get("charge_entity", entry.data.get("charge_entity", "number.battery_max_charge_power"))
    from .const import DOMAIN
    async_add_entities([
        ImportSensor(hass.data[DOMAIN][entry.entry_id]),
        ImportSensor(hass.data[DOMAIN][entry.entry_id], True),
        ChargeHistorySensor(hass, charge),
        ActiveExportTarget(hass.data[DOMAIN][entry.entry_id]),
        ManagerStatusSensor(hass.data[DOMAIN][entry.entry_id]),
        MorningDischargeStatusSensor(hass.data[DOMAIN][entry.entry_id]),
        NightTariffStatusSensor(hass.data[DOMAIN][entry.entry_id]),
    ])
