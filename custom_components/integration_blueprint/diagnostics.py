"""Diagnostics support for integration_blueprint."""

from dataclasses import asdict
from typing import TYPE_CHECKING

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

    from .models import (
        IntegrationBlueprintConfigEntry,
        IntegrationBlueprintDiagnosticsPayload,
    )

TO_REDACT: frozenset[str] = frozenset({CONF_PASSWORD, CONF_USERNAME})


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant,  # noqa: ARG001 -- part of the signature Home Assistant calls
    entry: IntegrationBlueprintConfigEntry,
) -> IntegrationBlueprintDiagnosticsPayload:
    """
    Return diagnostics without the entry title, which is the username.

    They are also asked for when the setup failed, and the runtime data only
    exists on a loaded entry.
    """
    post = None
    if entry.state is ConfigEntryState.LOADED:
        post = async_redact_data(asdict(entry.runtime_data.coordinator.data), TO_REDACT)
    return {
        "entry": {
            "version": entry.version,
            "domain": entry.domain,
            "data": async_redact_data(entry.data, TO_REDACT),
            "options": async_redact_data(entry.options, TO_REDACT),
        },
        "post": post,
    }
