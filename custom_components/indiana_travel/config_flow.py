"""Config flow for Indiana Travel Advisory integration."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers.selector import (
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .const import (
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    INDIANA_COUNTIES,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
    area_label,
)


class IndianaTravelConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Indiana Travel Advisory."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            counties = user_input.get("counties", [])
            scan_interval = user_input.get("scan_interval", DEFAULT_SCAN_INTERVAL)

            if not counties:
                errors["counties"] = "no_counties_selected"
            else:
                # Create a unique ID based on the selected counties
                unique_id = "_".join(sorted(c.lower().replace(" ", "_").replace(".", "") for c in counties))
                await self.async_set_unique_id(unique_id)
                self._abort_if_unique_id_configured()

                return self.async_create_entry(
                    title=f"Indiana Travel ({len(counties)} counties)",
                    data={"counties": counties, "scan_interval": scan_interval},
                )

        county_options = [
            {"value": county, "label": area_label(county)}
            for county in INDIANA_COUNTIES
        ]

        data_schema = vol.Schema(
            {
                vol.Required("counties"): SelectSelector(
                    SelectSelectorConfig(
                        options=county_options,
                        multiple=True,
                        mode=SelectSelectorMode.DROPDOWN,
                    )
                ),
                vol.Required("scan_interval", default=DEFAULT_SCAN_INTERVAL): NumberSelector(
                    NumberSelectorConfig(
                        min=MIN_SCAN_INTERVAL,
                        max=MAX_SCAN_INTERVAL,
                        step=1,
                        mode=NumberSelectorMode.BOX,
                        unit_of_measurement="minutes",
                    )
                ),
            }
        )

        return self.async_show_form(
            step_id="user",
            data_schema=data_schema,
            errors=errors,
        )
