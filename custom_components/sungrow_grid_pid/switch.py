"""Persist native SEM switches across Home Assistant restarts and reloads."""
from homeassistant.components.switch import SwitchEntity
from homeassistant.helpers.restore_state import RestoreEntity
from .const import DOMAIN


class ManagerSwitch(SwitchEntity, RestoreEntity):
    _attr_should_poll = False
    _attr_has_entity_name = False

    def __init__(self, manager, morning=False, tariff=False):
        self.manager, self.morning, self.tariff = manager, morning, tariff
        self._attr_name = (
            "SEM Night Tariff" if tariff else
            "SEM Morning Discharge" if morning else "SEM Grid Target"
        )
        self._attr_unique_id = (
            "sungrow_energy_manager_tariff" if tariff else
            "sungrow_energy_manager_morning" if morning
            else "sungrow_energy_manager_grid_target"
        )
        self.entity_id = (
            "switch.sem_night_tariff" if tariff else
            "switch.sem_morning_discharge" if morning
            else "switch.sem_grid_target"
        )
        # The manager reads its durable storage BEFORE adding platforms.
        self._attr_is_on = (
            manager.tariff_enabled if tariff else
            manager.morning_enabled if morning else manager.enabled
        )

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        # Migration from v4.0.4: the manager's Store did not contain these
        # switches, so use RestoreEntity for the first upgrade only.
        saved = (
            self.manager._saved_tariff_enabled if self.tariff else
            self.manager._saved_morning_enabled if self.morning
            else self.manager._saved_enabled
        )
        if saved is None:
            previous = await self.async_get_last_state()
            saved = bool(previous and previous.state == "on")
        self._attr_is_on = saved
        if self.tariff:
            self.manager.tariff_enabled = saved
        elif self.morning:
            self.manager.morning_enabled = saved
        else:
            self.manager.enabled = saved

    async def async_turn_on(self, **kwargs):
        if self.tariff:
            await self.manager.set_tariff(True)
        elif self.morning:
            self.manager.morning_enabled = True
            await self.manager.persist()
            self.manager.notify()
        else:
            await self.manager.start()
        self._attr_is_on = True
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs):
        if self.tariff:
            await self.manager.set_tariff(False)
        elif self.morning:
            self.manager.morning_enabled = False
            self.manager.exit_requested = self.manager.forced
            await self.manager.persist()
            if self.manager.forced:
                await self.manager.finish_forced()
            self.manager.notify()
        else:
            await self.manager.stop()
        self._attr_is_on = False
        self.async_write_ha_state()


class TariffDaySwitch(SwitchEntity):
    """Choose which starting nights receive the discounted tariff."""
    _attr_should_poll = False
    _attr_has_entity_name = False
    _attr_icon = "mdi:calendar-check"

    def __init__(self, manager, day):
        self.manager, self.day = manager, day
        names = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
        self._attr_name = f"SEM Discount {names[day]}"
        self._attr_unique_id = f"sungrow_energy_manager_discount_day_{day}"
        self.entity_id = f"switch.sem_discount_{names[day].lower()}"

    @property
    def is_on(self):
        return self.day in self.manager.tariff_days

    async def async_turn_on(self, **kwargs):
        await self.manager.set_tariff_day(self.day, True)
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs):
        await self.manager.set_tariff_day(self.day, False)
        self.async_write_ha_state()


class ImportSwitch(SwitchEntity):
    _attr_name = "SEM Import Control"
    _attr_unique_id = "sungrow_energy_manager_import_control"
    _attr_should_poll = False
    _attr_has_entity_name = False

    def __init__(self, manager):
        self.manager = manager
        self.entity_id = "switch.sem_import_control"

    @property
    def is_on(self):
        return self.manager.import_enabled

    async def async_turn_on(self, **kwargs):
        await self.manager.set_import(True)
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs):
        await self.manager.set_import(False)
        self.async_write_ha_state()


async def async_setup_entry(hass, entry, async_add_entities):
    manager = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([ImportSwitch(manager), ManagerSwitch(manager), ManagerSwitch(manager, True), ManagerSwitch(manager, tariff=True),
                        *(TariffDaySwitch(manager, day) for day in range(7))])
