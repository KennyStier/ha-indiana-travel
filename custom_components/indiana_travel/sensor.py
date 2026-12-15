"""Sensor platform for Indiana Travel Advisory."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, STATUS_ICONS, STATUS_SEVERITY, area_label
from .coordinator import IndianaTravelConfigEntry, IndianaTravelCoordinator, county_key


async def async_setup_entry(
    hass: HomeAssistant,
    entry: IndianaTravelConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up Indiana Travel Advisory sensors from a config entry."""
    coordinator = entry.runtime_data
    counties: list[str] = entry.data.get("counties", [])

    async_add_entities(
        IndianaTravelSensor(coordinator, county, entry) for county in counties
    )


class IndianaTravelSensor(CoordinatorEntity[IndianaTravelCoordinator], SensorEntity):
    """Sensor representing travel advisory status for an Indiana county."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: IndianaTravelCoordinator,
        county: str,
        entry: IndianaTravelConfigEntry,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._county = county
        self._attr_unique_id = f"{entry.entry_id}_{county.lower().replace(' ', '_').replace('.', '')}"
        self._attr_name = area_label(county)
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Indiana Travel Advisory",
            manufacturer="Indiana DHS",
            entry_type=DeviceEntryType.SERVICE,
        )

    @property
    def _county_data(self) -> dict | None:
        """Return this county's entry from the feed, if it has one."""
        return self.coordinator.data.get(county_key(self._county))

    @property
    def native_value(self) -> str | None:
        """Return the current travel advisory status.

        Unknown if the feed has no entry for the county: reporting "Normal"
        without data could hide a real advisory.
        """
        if (county_data := self._county_data) is None:
            return None
        return county_data["status"]

    @property
    def icon(self) -> str:
        """Return the icon based on the current status."""
        return STATUS_ICONS.get(self.native_value, "mdi:car")

    @property
    def extra_state_attributes(self) -> dict[str, str | int | None]:
        """Return additional state attributes."""
        if (county_data := self._county_data) is None:
            return {"county": self._county}

        return {
            "county": self._county,
            "raw_status": county_data["raw_status"],
            "posted_date": county_data["posted_date"],
            "severity": STATUS_SEVERITY.get(county_data["status"], 0),
        }
