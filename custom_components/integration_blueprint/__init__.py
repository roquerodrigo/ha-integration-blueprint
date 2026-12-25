"""Integration Blueprint integration for Home Assistant."""

from datetime import timedelta
from typing import TYPE_CHECKING, cast

from homeassistant.const import CONF_SCAN_INTERVAL, Platform
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import IntegrationBlueprintApiClient
from .const import DEFAULT_SCAN_INTERVAL_SECONDS, DOMAIN
from .coordinators import IntegrationBlueprintPostCoordinator
from .models import IntegrationBlueprintData

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.device_registry import DeviceEntry

    from .models import (
        IntegrationBlueprintConfigData,
        IntegrationBlueprintConfigEntry,
        IntegrationBlueprintOptionsData,
    )

PLATFORMS: tuple[Platform, ...] = (Platform.SENSOR,)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: IntegrationBlueprintConfigEntry,
) -> bool:
    """Set up Integration Blueprint from a config entry."""
    config = cast("IntegrationBlueprintConfigData", entry.data)
    options = cast("IntegrationBlueprintOptionsData", entry.options)
    client = IntegrationBlueprintApiClient(
        username=config["username"],
        password=config["password"],
        session=async_get_clientsession(hass),
    )
    coordinator = IntegrationBlueprintPostCoordinator(
        hass=hass,
        config_entry=entry,
        client=client,
        scan_interval=timedelta(
            seconds=options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL_SECONDS),
        ),
    )
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = IntegrationBlueprintData(
        client=client,
        coordinator=coordinator,
    )

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(
    hass: HomeAssistant,
    entry: IntegrationBlueprintConfigEntry,
) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_config_entry_device(
    hass: HomeAssistant,  # noqa: ARG001 -- part of the signature Home Assistant calls
    entry: IntegrationBlueprintConfigEntry,
    device_entry: DeviceEntry,
) -> bool:
    """
    Allow deleting devices this entry no longer provides.

    Without this hook Home Assistant hides the "delete device" button, and a
    device the account stopped exposing stays in the registry until the whole
    entry is deleted.

    This blueprint serves one device keyed by the entry id, so only that one is
    refused. An integration serving one device per upstream item refuses the
    identifiers present in the latest payload, after checking that the entry is
    loaded: ``runtime_data`` does not exist on an unloaded entry.
    """
    return (DOMAIN, entry.entry_id) not in device_entry.identifiers
