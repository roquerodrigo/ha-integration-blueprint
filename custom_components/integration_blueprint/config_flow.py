"""Config flow for integration_blueprint."""

from typing import TYPE_CHECKING, cast

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_create_clientsession
from homeassistant.util import slugify

from .api import (
    IntegrationBlueprintApiClient,
    IntegrationBlueprintApiClientAuthenticationError,
    IntegrationBlueprintApiClientCommunicationError,
    IntegrationBlueprintApiClientError,
)
from .const import DOMAIN, LOGGER
from .flows import IntegrationBlueprintOptionsFlow, build_credentials_schema

if TYPE_CHECKING:
    from collections.abc import Mapping

    from .models import IntegrationBlueprintConfigData, IntegrationBlueprintConfigEntry


class IntegrationBlueprintFlowHandler(ConfigFlow, domain=DOMAIN):
    """Config flow for Integration Blueprint."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: IntegrationBlueprintConfigEntry,  # noqa: ARG004 -- part of the signature Home Assistant calls
    ) -> IntegrationBlueprintOptionsFlow:
        """Return the options flow handler."""
        return IntegrationBlueprintOptionsFlow()

    # Home Assistant declares ``dict[str, Any] | None`` for the input of the
    # steps; the narrower type is what the form schema guarantees.
    async def async_step_user(  # type: ignore[override]
        self,
        user_input: IntegrationBlueprintConfigData | None = None,
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = await self._async_validate(user_input)
            if not errors:
                await self.async_set_unique_id(slugify(user_input["username"]))
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=user_input["username"],
                    data=user_input,
                )
        return self.async_show_form(
            step_id="user",
            data_schema=build_credentials_schema(
                default_username=user_input["username"] if user_input else None,
            ),
            errors=errors,
        )

    async def async_step_reauth(
        self,
        entry_data: Mapping[str, str],  # noqa: ARG002 -- part of the signature Home Assistant calls
    ) -> ConfigFlowResult:
        """Start reauthentication after the API rejected the credentials."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self,
        user_input: IntegrationBlueprintConfigData | None = None,
    ) -> ConfigFlowResult:
        """Ask for new credentials of the same account."""
        return await self._async_update_credentials(
            "reauth_confirm", self._get_reauth_entry(), user_input
        )

    async def async_step_reconfigure(
        self,
        user_input: IntegrationBlueprintConfigData | None = None,
    ) -> ConfigFlowResult:
        """Edit the credentials of an existing entry."""
        return await self._async_update_credentials(
            "reconfigure", self._get_reconfigure_entry(), user_input
        )

    async def _async_update_credentials(
        self,
        step_id: str,
        entry: IntegrationBlueprintConfigEntry,
        user_input: IntegrationBlueprintConfigData | None,
    ) -> ConfigFlowResult:
        """Show the credentials form and update the entry once they work."""
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = await self._async_validate(user_input)
            if not errors:
                await self.async_set_unique_id(slugify(user_input["username"]))
                self._abort_if_unique_id_mismatch()
                return self.async_update_reload_and_abort(
                    entry,
                    data_updates=user_input,
                )
        config = cast("IntegrationBlueprintConfigData", entry.data)
        return self.async_show_form(
            step_id=step_id,
            data_schema=build_credentials_schema(default_username=config["username"]),
            errors=errors,
        )

    async def _async_validate(
        self,
        user_input: IntegrationBlueprintConfigData,
    ) -> dict[str, str]:
        """Test the credentials and return the form errors, empty on success."""
        session = async_create_clientsession(self.hass, auto_cleanup=False)
        try:
            await IntegrationBlueprintApiClient(
                username=user_input["username"],
                password=user_input["password"],
                session=session,
            ).async_get_post()
        except IntegrationBlueprintApiClientAuthenticationError as exception:
            LOGGER.debug("Credentials rejected: %s", exception)
            return {"base": "auth"}
        except IntegrationBlueprintApiClientCommunicationError as exception:
            LOGGER.debug("API unreachable: %s", exception)
            return {"base": "connection"}
        except IntegrationBlueprintApiClientError:
            LOGGER.exception("Failed to validate credentials")
            return {"base": "unknown"}
        finally:
            session.detach()
        return {}
