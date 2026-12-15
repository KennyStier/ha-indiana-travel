"""Data update coordinator for Indiana Travel Advisory."""

from __future__ import annotations

import logging
from datetime import timedelta
from xml.etree import ElementTree

import aiohttp

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import DATA_URL, DEFAULT_SCAN_INTERVAL, DOMAIN, STATUS_MAP, STATUS_NORMAL

_LOGGER = logging.getLogger(__name__)

type IndianaTravelConfigEntry = ConfigEntry[IndianaTravelCoordinator]


def county_key(county: str) -> str:
    """Return the lookup key for a county name.

    The feed's capitalization differs from the usual spelling for some
    counties (it has "Dekalb" for DeKalb), so names are compared case-insensitively.
    """
    return county.strip().casefold()


class IndianaTravelCoordinator(DataUpdateCoordinator[dict[str, dict]]):
    """Coordinator to fetch Indiana travel advisory data."""

    config_entry: IndianaTravelConfigEntry

    def __init__(self, hass: HomeAssistant, entry: IndianaTravelConfigEntry) -> None:
        """Initialize the coordinator."""
        scan_interval = entry.data.get("scan_interval", DEFAULT_SCAN_INTERVAL)
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(minutes=scan_interval),
        )
        self._unknown_statuses: set[str] = set()

    async def _async_update_data(self) -> dict[str, dict]:
        """Fetch data from the Indiana DHS travel advisory feed."""
        session = async_get_clientsession(self.hass)
        try:
            async with session.get(DATA_URL, timeout=aiohttp.ClientTimeout(total=30)) as response:
                response.raise_for_status()
                xml_text = await response.text()
        except (aiohttp.ClientError, TimeoutError) as err:
            raise UpdateFailed(f"Error fetching travel advisory data: {err}") from err

        try:
            return self._parse_xml(xml_text)
        except ElementTree.ParseError as err:
            raise UpdateFailed(f"Error parsing travel advisory XML: {err}") from err

    def _parse_xml(self, xml_text: str) -> dict[str, dict]:
        """Parse the XML response into county data, keyed by county_key()."""
        root = ElementTree.fromstring(xml_text)
        counties = {}

        for status_elem in root.findall("PLA_BurnBan.dbo.Status"):
            county_elem = status_elem.find("county")
            travel_status_elem = status_elem.find("travel_status")
            posted_date_elem = status_elem.find("posted_date")

            if county_elem is None or travel_status_elem is None:
                continue

            county = county_elem.text
            if county is None:
                continue

            raw_status = (travel_status_elem.text or "").strip() or "No Elevated Status Reported"
            status = STATUS_MAP.get(raw_status)
            if status is None:
                if raw_status not in self._unknown_statuses:
                    self._unknown_statuses.add(raw_status)
                    _LOGGER.warning(
                        "Unknown travel status %r from the IDHS feed (first seen for %s); "
                        "reporting it as %s. Please open an issue for the integration",
                        raw_status,
                        county,
                        STATUS_NORMAL,
                    )
                status = STATUS_NORMAL

            posted_date = None
            if posted_date_elem is not None and posted_date_elem.text:
                posted_date = posted_date_elem.text

            counties[county_key(county)] = {
                "status": status,
                "raw_status": raw_status,
                "posted_date": posted_date,
            }

        return counties
