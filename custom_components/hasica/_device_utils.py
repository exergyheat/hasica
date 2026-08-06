"""Shared device-identity helpers for ASIC Miner integration."""

from __future__ import annotations

import logging
import re

from pyasic_rs.data import MinerData

_LOGGER = logging.getLogger(__name__)

_MAC_CHARS_RE = re.compile(r"[0-9a-fA-F]")
IP_UNIQUE_ID_RE = re.compile(r"^\d+\.\d+\.\d+\.\d+$")


def normalize_mac(mac: str) -> str:
    """Normalize a MAC address to lowercase colon-separated form."""
    hex_chars = "".join(_MAC_CHARS_RE.findall(mac))
    if len(hex_chars) != 12:
        return mac.lower()
    return ":".join(hex_chars[i : i + 2] for i in range(0, 12, 2)).lower()


def unique_id_for_data(data: MinerData, ip: str) -> str:
    """Pick the most stable identifier available: MAC, then serial, then IP."""
    if data.mac:
        return normalize_mac(data.mac)
    if data.serial_number:
        return data.serial_number
    _LOGGER.warning(
        "Miner at %s exposes neither a MAC address nor a serial number; "
        "falling back to its IP as the unique ID. This entry will not "
        "survive an IP change.",
        ip,
    )
    return ip
