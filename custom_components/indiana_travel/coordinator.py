"""Data update coordinator for Indiana Travel Advisory."""

from __future__ import annotations

import logging
from datetime import timedelta
from xml.etree import ElementTree

import aiohttp

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import DATA_URL, DEFAULT_SCAN_INTERVAL, DOMAIN, STATUS_MAP, STATUS_NORMAL

_LOGGER = logging.getLogger(__name__)


class IndianaTravelCoordinator(DataUpdateCoordinator[dict[str, dict]]):
    """Coordinator to fetch Indiana travel advisory data."""

    def __init__(self, hass: HomeAssistant, scan_interval: int = DEFAULT_SCAN_INTERVAL) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(minutes=scan_interval),
        )

    async def _async_update_data(self) -> dict[str, dict]:
        """Fetch data from the Indiana DHS travel advisory feed."""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(DATA_URL, timeout=aiohttp.ClientTimeout(total=30)) as response:
                    response.raise_for_status()
                    xml_text = await response.text()
        except aiohttp.ClientError as err:
            raise UpdateFailed(f"Error fetching travel advisory data: {err}") from err

        try:
            return self._parse_xml(xml_text)
        except ElementTree.ParseError as err:
            raise UpdateFailed(f"Error parsing travel advisory XML: {err}") from err

    def _parse_xml(self, xml_text: str) -> dict[str, dict]:
        """Parse the XML response into a dictionary of county data."""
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

            raw_status = travel_status_elem.text or "No Elevated Status Reported"
            status = STATUS_MAP.get(raw_status, STATUS_NORMAL)

            posted_date = None
            if posted_date_elem is not None and posted_date_elem.text:
                posted_date = posted_date_elem.text

            counties[county] = {
                "status": status,
                "raw_status": raw_status,
                "posted_date": posted_date,
            }

        return counties
