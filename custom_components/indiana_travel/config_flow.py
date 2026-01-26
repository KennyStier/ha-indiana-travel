"""Config flow for Indiana Travel Advisory integration."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers.selector import (
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .const import DOMAIN, INDIANA_COUNTIES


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

            if not counties:
                errors["counties"] = "no_counties_selected"
            else:
                # Create a unique ID based on the selected counties
                unique_id = "_".join(sorted(c.lower().replace(" ", "_").replace(".", "") for c in counties))
                await self.async_set_unique_id(unique_id)
                self._abort_if_unique_id_configured()

                return self.async_create_entry(
                    title=f"Indiana Travel ({len(counties)} counties)",
                    data={"counties": counties},
                )

        county_options = [
            {"value": county, "label": f"{county} County"}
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
            }
        )

        return self.async_show_form(
            step_id="user",
            data_schema=data_schema,
            errors=errors,
        )
