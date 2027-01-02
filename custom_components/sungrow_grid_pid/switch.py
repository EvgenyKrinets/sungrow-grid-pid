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
        if self.manager.paired_master:
            raise ValueError("Switch off Model Control in Solar to edit the manual mode")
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
        if self.manager.paired_master:
            raise ValueError("Switch off Model Control in Solar to edit the manual mode")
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


class ModelSwitch(SwitchEntity):
    """Persist owner intent independently of the current daily proposal."""

    _attr_name = "SEM Model Control"
    _attr_unique_id = "sungrow_energy_manager_model_control"
    _attr_should_poll = False
    _attr_has_entity_name = False
    _attr_icon = "mdi:solar-power-variant"

    def __init__(self, manager):
        self.manager = manager
        self.entity_id = "switch.sem_model_control"
        self._last = None

    @property
    def is_on(self):
        return self.manager.model_enabled

    def _display(self):
        """Report the loop's last target separately from the inverter's output."""
        manager = self.manager
        baseline = manager.params.get("export_target")
        running = (manager.effective_grid and manager._ready and not manager.forced
                   and not manager._resume_scene_pending and not manager._model_cancel
                   and manager.model_status not in ("restoring", "error", "waiting")
                   and (not manager.model_enabled or manager.model_status == "active"
                        or (not manager.paired_master and manager._model_source() is not None))
                   and manager.status.startswith("Grid Target:"))
        evidence = None
        try:
            source = manager._model_source()
            if callable(getattr(source, "display_status", None)):
                evidence = source.display_status(manager)
        except Exception:
            # An absent or incompatible dashboard peer cannot interrupt control.
            evidence = None
        # A matching HA number is a readback, not a hardware acknowledgement.
        record = manager._model_journal
        readback = None
        if record and manager.model_status == "active":
            try:
                readback = manager._model_charge() == record["command"]
            except (ValueError, KeyError, TypeError, AttributeError, OverflowError):
                pass
        return {
            "revision": manager.model_revision,
            **({"ramp_w_min": manager.ramp_w_min, "holding_charge": manager._holding_charge}
               if manager._surplus else {}),
            "charge_readback": readback,
            "version": 1, "base_w": baseline, "grid": manager.effective_grid,
            "dispatch": manager.owner_display(),
            "running": bool(running), "solar": evidence,
            "restore_blocked": manager.model_enabled and manager.restore_blocked,
            "soc": manager.setting("soc_entity"),
            "reserve": manager.setting("reserve_soc_entity"),
            "export": manager.setting("export_entity"),
        }

    @property
    def extra_state_attributes(self):
        return {
            "display": self._display(),
            "sem_model_control": True,
            "model_status": self.manager.model_status,
            "target_w": self.manager.model_target_w,
            "reason": self.manager.model_reason,
            "expires_at": self.manager.model_expires_at,
            "gain": self.manager.model_gain,
        }

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.manager.model_entity_id = self.entity_id
        self.manager.add_listener(self._publish)

    async def async_will_remove_from_hass(self):
        self.manager.listeners.remove(self._publish)
        self.manager.model_entity_id = None
        await super().async_will_remove_from_hass()

    def _publish(self):
        current = (self.is_on, self.extra_state_attributes)
        if current != self._last:
            self._last = current
            self.async_write_ha_state()

    async def async_turn_on(self, **kwargs):
        # Enabling device control requires an authenticated administrator.
        uid = getattr(getattr(self, "_context", None), "user_id", None)
        user = await self.hass.auth.async_get_user(uid) if uid else None
        if user is None or not user.is_admin:
            from homeassistant.exceptions import HomeAssistantError
            raise HomeAssistantError("Only a Home Assistant administrator can enable model control")
        if getattr(self.manager._model_source(),"master_contract",None)==1:
            from homeassistant.exceptions import HomeAssistantError
            raise HomeAssistantError("Enable model control in Solar Yield Forecast")
        await self.manager.set_model(True)
        self._publish()

    async def async_turn_off(self, **kwargs):
        await self.manager.set_model(False)
        self._publish()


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
    async_add_entities([ModelSwitch(manager), ImportSwitch(manager), ManagerSwitch(manager), ManagerSwitch(manager, True), ManagerSwitch(manager, tariff=True),
                        *(TariffDaySwitch(manager, day) for day in range(7))])
