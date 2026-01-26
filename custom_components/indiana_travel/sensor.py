"""Sensor platform for Indiana Travel Advisory."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    DOMAIN,
    STATUS_ICONS,
    STATUS_NORMAL,
    STATUS_SEVERITY,
)
from .coordinator import IndianaTravelCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Indiana Travel Advisory sensors from a config entry."""
    coordinator: IndianaTravelCoordinator = hass.data[DOMAIN][entry.entry_id]
    counties: list[str] = entry.data.get("counties", [])

    entities = [
        IndianaTravelSensor(coordinator, county, entry)
        for county in counties
    ]

    async_add_entities(entities)


class IndianaTravelSensor(CoordinatorEntity[IndianaTravelCoordinator], SensorEntity):
    """Sensor representing travel advisory status for an Indiana county."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: IndianaTravelCoordinator,
        county: str,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._county = county
        self._attr_unique_id = f"{entry.entry_id}_{county.lower().replace(' ', '_').replace('.', '')}"
        self._attr_name = f"{county} County"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Indiana Travel Advisory",
            manufacturer="Indiana DHS",
            entry_type=DeviceEntryType.SERVICE,
        )

    @property
    def native_value(self) -> str:
        """Return the current travel advisory status."""
        if self.coordinator.data is None:
            return STATUS_NORMAL

        county_data = self.coordinator.data.get(self._county)
        if county_data is None:
            return STATUS_NORMAL

        return county_data.get("status", STATUS_NORMAL)

    @property
    def icon(self) -> str:
        """Return the icon based on the current status."""
        return STATUS_ICONS.get(self.native_value, "mdi:car")

    @property
    def extra_state_attributes(self) -> dict[str, str | int | None]:
        """Return additional state attributes."""
        if self.coordinator.data is None:
            return {}

        county_data = self.coordinator.data.get(self._county, {})
        status = county_data.get("status", STATUS_NORMAL)

        return {
            "county": self._county,
            "raw_status": county_data.get("raw_status"),
            "posted_date": county_data.get("posted_date"),
            "severity": STATUS_SEVERITY.get(status, 0),
        }

    @callback
    def _handle_coordinator_update(self) -> None:
        """Handle updated data from the coordinator."""
        self.async_write_ha_state()
