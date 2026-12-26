"""Access Lovelace on HA 2025.1 (mapping) and newer releases (LovelaceData)."""
from collections.abc import Mapping

from homeassistant.components import frontend
from homeassistant.components.lovelace import const


def lovelace_field(hass, name):
    """Return None while Lovelace is starting up."""
    data = hass.data.get(getattr(const, "LOVELACE_DATA", const.DOMAIN))
    if isinstance(data, Mapping):
        return data.get(name)
    return getattr(data, name, None)


def panel_exists(hass, path):
    """Use the public check where available, otherwise the legacy panel map."""
    check = getattr(frontend, "async_panel_exists", None)
    if check is not None:
        return check(hass, path)
    return path in hass.data.get(frontend.DATA_PANELS, {})
