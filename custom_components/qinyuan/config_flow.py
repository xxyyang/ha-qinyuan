"""Config flow for Qinyuan Water Purifier integration."""
from __future__ import annotations

from collections.abc import Mapping
import logging
from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.config_entries import ConfigFlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import QinyuanApiClient, QinyuanApiError, QinyuanAuthError
from .const import CONF_APP_SECRET, CONF_AUTH_TOKEN, CONF_IOT_TOKEN, DOMAIN

_LOGGER = logging.getLogger(__name__)


def _build_user_schema(defaults: Mapping[str, Any] | None = None) -> vol.Schema:
    defaults = defaults or {}
    return vol.Schema(
        {
            vol.Required(CONF_AUTH_TOKEN, default=defaults.get(CONF_AUTH_TOKEN, "")): str,
            vol.Optional(CONF_IOT_TOKEN, default=defaults.get(CONF_IOT_TOKEN) or ""): str,
            vol.Optional(CONF_APP_SECRET, default=defaults.get(CONF_APP_SECRET) or ""): str,
        }
    )


class QinyuanConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Qinyuan."""

    VERSION = 1

    async def _async_validate_credentials(
        self, user_input: dict[str, Any]
    ) -> tuple[dict[str, str], dict[str, Any] | None]:
        auth_token = user_input[CONF_AUTH_TOKEN].strip()
        iot_token = user_input.get(CONF_IOT_TOKEN, "").strip() or None
        app_secret = user_input.get(CONF_APP_SECRET, "").strip() or None

        session = async_get_clientsession(self.hass)
        api = QinyuanApiClient(auth_token, iot_token, app_secret, session=session)
        errors: dict[str, str] = {}

        try:
            devices = await api.async_get_device_list()
        except QinyuanAuthError:
            errors["base"] = "invalid_auth"
            return errors, None
        except QinyuanApiError:
            errors["base"] = "cannot_connect"
            return errors, None

        if not devices:
            errors["base"] = "no_devices"
            return errors, None

        return errors, {
            CONF_AUTH_TOKEN: auth_token,
            CONF_IOT_TOKEN: iot_token,
            CONF_APP_SECRET: app_secret,
        }

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            errors, data = await self._async_validate_credentials(user_input)
            if data is not None:
                await self.async_set_unique_id("qinyuan_account")
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title="沁园净水机", data=data)

        return self.async_show_form(
            step_id="user",
            data_schema=_build_user_schema(user_input),
            errors=errors,
        )

    async def async_step_reauth(
        self, entry_data: Mapping[str, Any]
    ) -> ConfigFlowResult:
        """Handle re-authentication when Qinyuan credentials expire."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Confirm re-authentication with updated tokens."""
        errors: dict[str, str] = {}
        reauth_entry = self._get_reauth_entry()

        if user_input is not None:
            errors, data = await self._async_validate_credentials(user_input)
            if data is not None:
                return self.async_update_reload_and_abort(reauth_entry, data_updates=data)

        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=_build_user_schema(user_input or reauth_entry.data),
            errors=errors,
        )
