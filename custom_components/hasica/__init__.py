"""ASIC Miner integration for Home Assistant."""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PASSWORD, CONF_USERNAME, Platform
from homeassistant.core import HomeAssistant

from pyasic_rs import MinerFactory

from ._device_utils import IP_UNIQUE_ID_RE, normalize_mac
from .const import DOMAIN
from .coordinator import MinerCoordinator

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.SWITCH,
    Platform.BUTTON,
    Platform.NUMBER,
]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up ASIC Miner from a config entry."""
    coordinator = MinerCoordinator(
        hass,
        ip=entry.data[CONF_HOST],
        username=entry.data.get(CONF_USERNAME),
        password=entry.data.get(CONF_PASSWORD),
    )
    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    if unload_ok := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok


async def async_migrate_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Migrate an old config entry to the current version."""
    if entry.version == 1:
        new_unique_id = None
        if entry.unique_id and IP_UNIQUE_ID_RE.match(entry.unique_id):
            ip = entry.data[CONF_HOST]
            username = entry.data.get(CONF_USERNAME)
            password = entry.data.get(CONF_PASSWORD)
            try:
                factory = MinerFactory()
                miner = await factory.get_miner(ip)
                if miner is None:
                    raise ConnectionError
                if username and password:
                    miner.set_auth(username, password)
                data = await miner.get_data()
                if not data.mac:
                    raise ValueError("miner did not report a MAC address")
            except Exception:  # noqa: BLE001
                _LOGGER.warning(
                    "Could not migrate config entry %s to a MAC-based unique ID "
                    "(miner at %s was unreachable or did not report a MAC); "
                    "keeping the IP-based unique ID for now",
                    entry.title,
                    ip,
                    exc_info=True,
                )
            else:
                new_unique_id = normalize_mac(data.mac)

        hass.config_entries.async_update_entry(
            entry, unique_id=new_unique_id or entry.unique_id, version=2
        )

    return True
