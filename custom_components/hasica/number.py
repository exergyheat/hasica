"""Number platform for ASIC Miner integration."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfPower
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from pyasic_rs.data import TuningTarget

from .const import DOMAIN
from .coordinator import MinerCoordinator
from .entity import MinerEntity


class PowerLimitNumber(MinerEntity, NumberEntity):
    """Set the miner's power limit in watts."""

    _attr_name = "Power Limit"
    _attr_icon = "mdi:flash"
    _attr_native_unit_of_measurement = UnitOfPower.WATT
    _attr_native_step = 10.0
    _attr_mode = NumberMode.BOX

    _DEFAULT_MIN_VALUE = 1.0
    _DEFAULT_MAX_VALUE = 10_000.0

    def __init__(self, coordinator: MinerCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{self._device_unique_id}_power_limit"

    @property
    def native_value(self) -> float | None:
        data = self.coordinator.data
        if data is None:
            return None
        if isinstance(data.tuning_target, TuningTarget.Power):
            return data.tuning_target.watts
        return data.wattage  # fall back to current draw if no power target is set

    @property
    def native_min_value(self) -> float:
        minimum = self._power_bound("minimum")
        return minimum if minimum is not None else self._DEFAULT_MIN_VALUE

    @property
    def native_max_value(self) -> float:
        maximum = self._power_bound("maximum")
        return maximum if maximum is not None else self._DEFAULT_MAX_VALUE

    def _power_bound(self, attr: str) -> float | None:
        """Read a power tuning bound (in watts) from firmware-reported capabilities."""
        data = self.coordinator.data
        if data is None or data.tuning_capabilities is None:
            return None
        power_caps = data.tuning_capabilities.power
        if power_caps is None:
            return None
        bound = getattr(power_caps, attr)
        if isinstance(bound, TuningTarget.Power):
            return bound.watts
        return None

    async def async_set_native_value(self, value: float) -> None:
        await self.coordinator.miner.set_power_limit(value)
        await self.coordinator.async_request_refresh()


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: MinerCoordinator = hass.data[DOMAIN][entry.entry_id]

    entities: list[MinerEntity] = []

    if coordinator.miner.supports_set_power_limit:
        entities.append(PowerLimitNumber(coordinator))

    async_add_entities(entities)
