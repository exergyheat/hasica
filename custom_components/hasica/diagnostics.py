"""Diagnostics support for ASIC Miner integration."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import DOMAIN
from .coordinator import MinerCoordinator

TO_REDACT = {"ip", "mac", "username", "password"}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    coordinator: MinerCoordinator = hass.data[DOMAIN][entry.entry_id]
    miner = coordinator.miner
    data = coordinator.data

    logs = await miner.read_logs() if miner.supports_read_logs else None

    return {
        "miner_data": async_redact_data(data.model_dump(), TO_REDACT),
        "logs": logs,
    }
