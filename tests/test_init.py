from datetime import timedelta

import pytest
from homeassistant.config_entries import SOURCE_REAUTH, ConfigEntryState
from homeassistant.helpers import device_registry as dr

from custom_components.integration_blueprint import async_remove_config_entry_device
from custom_components.integration_blueprint.api import (
    IntegrationBlueprintApiClientAuthenticationError,
    IntegrationBlueprintApiClientCommunicationError,
)
from custom_components.integration_blueprint.const import (
    DEFAULT_SCAN_INTERVAL_SECONDS,
    DOMAIN,
)


async def test_setup_loads_the_entry(loaded_entry):
    assert loaded_entry.state is ConfigEntryState.LOADED


async def test_unload(hass, loaded_entry):
    assert await hass.config_entries.async_unload(loaded_entry.entry_id)
    assert loaded_entry.state is ConfigEntryState.NOT_LOADED


async def test_setup_retries_when_the_api_is_unreachable(hass, config_entry, get_post):
    get_post.side_effect = IntegrationBlueprintApiClientCommunicationError("offline")
    await hass.config_entries.async_setup(config_entry.entry_id)
    assert config_entry.state is ConfigEntryState.SETUP_RETRY


async def test_setup_starts_reauth_when_the_credentials_are_rejected(
    hass, config_entry, get_post
):
    get_post.side_effect = IntegrationBlueprintApiClientAuthenticationError("rejected")
    await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    assert config_entry.state is ConfigEntryState.SETUP_ERROR
    [flow] = hass.config_entries.flow.async_progress()
    assert flow["context"]["source"] == SOURCE_REAUTH


@pytest.mark.parametrize(
    ("options", "seconds"),
    [({}, DEFAULT_SCAN_INTERVAL_SECONDS), ({"scan_interval": 60}, 60)],
)
async def test_polling_interval(hass, config_entry, get_post, options, seconds):
    hass.config_entries.async_update_entry(config_entry, options=options)
    await hass.config_entries.async_setup(config_entry.entry_id)
    coordinator = config_entry.runtime_data.coordinator
    assert coordinator.update_interval == timedelta(seconds=seconds)


async def test_the_device_of_the_entry_cannot_be_removed(hass, loaded_entry):
    device = dr.async_get(hass).async_get_device_by_identifier(
        (DOMAIN, loaded_entry.entry_id), loaded_entry.entry_id
    )
    assert device is not None
    assert not await async_remove_config_entry_device(hass, loaded_entry, device)


async def test_a_stale_device_can_be_removed_even_when_unloaded(hass, loaded_entry):
    stale = dr.async_get(hass).async_get_or_create(
        config_entry_id=loaded_entry.entry_id,
        identifiers={(DOMAIN, "device-that-went-away")},
    )
    assert await async_remove_config_entry_device(hass, loaded_entry, stale)
    await hass.config_entries.async_unload(loaded_entry.entry_id)
    assert await async_remove_config_entry_device(hass, loaded_entry, stale)
