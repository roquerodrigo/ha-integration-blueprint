from datetime import timedelta

import pytest
from homeassistant.config_entries import SOURCE_REAUTH
from homeassistant.const import STATE_UNAVAILABLE
from pytest_homeassistant.common import async_fire_time_changed

from custom_components.integration_blueprint.api import (
    IntegrationBlueprintApiClientAuthenticationError,
    IntegrationBlueprintApiClientCommunicationError,
    IntegrationBlueprintApiClientError,
)
from custom_components.integration_blueprint.const import FAILURE_GRACE_PERIOD

from ..conftest import POST

OFFLINE = IntegrationBlueprintApiClientCommunicationError("offline")


@pytest.fixture
def poll(hass, freezer, loaded_entry):
    async def _poll(after: timedelta) -> str:
        freezer.tick(after)
        await loaded_entry.runtime_data.coordinator.async_refresh()
        await hass.async_block_till_done()
        [state] = hass.states.async_all("sensor")
        return state.state

    return _poll


async def test_a_short_outage_keeps_the_last_post(poll, get_post):
    get_post.side_effect = OFFLINE
    assert await poll(timedelta(0)) == POST.title
    assert await poll(FAILURE_GRACE_PERIOD - timedelta(seconds=1)) == POST.title


async def test_a_long_outage_ends_on_the_next_successful_poll(poll, get_post):
    get_post.side_effect = OFFLINE
    await poll(timedelta(0))
    assert await poll(FAILURE_GRACE_PERIOD) == STATE_UNAVAILABLE
    get_post.side_effect = None
    assert await poll(timedelta(minutes=1)) == POST.title
    get_post.side_effect = OFFLINE
    assert await poll(timedelta(minutes=1)) == POST.title


@pytest.mark.parametrize(
    ("exception", "level"),
    [(OFFLINE, "INFO"), (IntegrationBlueprintApiClientError("unexpected"), "ERROR")],
)
async def test_an_unreachable_service_is_not_logged_as_an_error(
    poll, get_post, caplog, exception, level
):
    get_post.side_effect = exception
    await poll(timedelta(0))
    await poll(FAILURE_GRACE_PERIOD)
    [record] = [
        r
        for r in caplog.records
        if str(exception) in r.getMessage() and r.levelname != "DEBUG"
    ]
    assert record.levelname == level


async def test_rejected_credentials_start_reauth_at_once(hass, poll, get_post):
    get_post.side_effect = IntegrationBlueprintApiClientAuthenticationError("rejected")
    assert await poll(timedelta(0)) == STATE_UNAVAILABLE
    [flow] = hass.config_entries.flow.async_progress()
    assert flow["context"]["source"] == SOURCE_REAUTH


async def test_the_entry_polls_on_its_interval(hass, freezer, loaded_entry, get_post):
    get_post.reset_mock()
    freezer.tick(loaded_entry.runtime_data.coordinator.update_interval * 1.1)
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    get_post.assert_awaited_once()
