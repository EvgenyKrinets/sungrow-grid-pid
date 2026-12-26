"""Run separately with real Home Assistant. All storage lives in a temporary folder."""
from datetime import time
from tempfile import TemporaryDirectory
from unittest import IsolatedAsyncioTestCase

from homeassistant.components import frontend, lovelace
from homeassistant.components.lovelace import const, dashboard, resources
from homeassistant.core import HomeAssistant

from custom_components.sungrow_grid_pid.frontend import (
    CARD_URL, MORE_INFO_URL, _try_register_resource,
)
from custom_components.sungrow_grid_pid.installer import install_dashboard
from custom_components.sungrow_grid_pid.lovelace_compat import panel_exists
from custom_components.sungrow_grid_pid.manager import EnergyManager
from custom_components.sungrow_grid_pid.sensor import NightTariffStatusSensor


class LovelaceCompatibilityTests(IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.hass = HomeAssistant(directory.name)
        self.addAsyncCleanup(self.hass.async_stop, force=True)
        self.pages = {None: dashboard.LovelaceStorage(self.hass, None)}
        self.resources = resources.ResourceStorageCollection(self.hass, self.pages[None])

    def setup_lovelace(self):
        frontend.async_register_built_in_panel(self.hass, "profile")
        if hasattr(lovelace, "LovelaceData"):
            self.hass.data[const.LOVELACE_DATA] = lovelace.LovelaceData(
                resource_mode="storage", dashboards=self.pages,
                resources=self.resources, yaml_dashboards={},
            )
        else:
            self.hass.data[const.DOMAIN] = {
                "dashboards": self.pages, "resources": self.resources,
            }

    async def test_resources_startup_and_reload(self):
        self.assertFalse(await _try_register_resource(self.hass))
        self.setup_lovelace()
        self.assertFalse(await _try_register_resource(self.hass))
        await self.resources.async_get_info()
        await self.resources.async_create_item({
            "url": "/sungrow_grid_pid/4.1.2/sungrow-grid-pid-card.js", "res_type": "module",
        })
        for _ in range(2):
            self.assertTrue(await _try_register_resource(self.hass))
        self.assertCountEqual(
            [item["url"] for item in self.resources.async_items()], [CARD_URL, MORE_INFO_URL]
        )

    async def test_preserve_dashboard_on_reinstall(self):
        self.setup_lovelace()
        path = "sungrow-grid-pid"
        await install_dashboard(self.hass)
        self.assertTrue(panel_exists(self.hass, path))
        page = self.pages[path]
        config = dict(await page.async_load(False))
        config["title"] = "Personal dashboard"
        await page.async_save(config)
        await install_dashboard(self.hass)
        self.assertIs(self.pages[path], page)
        self.assertEqual(await page.async_load(False), config)

    async def test_status_sensor_snapshot(self):
        manager = object.__new__(EnergyManager)
        manager.hass = self.hass
        manager.tariff_start, manager.tariff_end = time(23, 17), time(7, 43)
        manager.tariff_days = {6, 0, 1, 2, 3}
        manager.tariff_enabled = False
        sensor = NightTariffStatusSensor(manager)
        self.assertEqual(sensor.extra_state_attributes, {
            "start": "23:17:00", "end": "07:43:00", "iso_weekdays": [1, 2, 3, 4, 7],
            "time_zone": self.hass.config.time_zone, "schema": 1, "control_enabled": False,
        })

    async def test_do_not_overwrite_yaml_dashboard(self):
        self.setup_lovelace()
        path = "sungrow-grid-pid"
        page = self.pages[path] = dashboard.LovelaceYAML(self.hass, path, {"filename": "test.yaml"})
        await install_dashboard(self.hass)
        self.assertIs(self.pages[path], page)
        self.assertFalse(panel_exists(self.hass, path))
