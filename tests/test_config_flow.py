from unittest.mock import patch

import pytest
from homeassistant.config_entries import SOURCE_USER, ConfigEntryState
from homeassistant.data_entry_flow import FlowResultType

from custom_components.integration_blueprint.api import (
    IntegrationBlueprintApiClientAuthenticationError,
    IntegrationBlueprintApiClientCommunicationError,
    IntegrationBlueprintApiClientError,
)
from custom_components.integration_blueprint.const import DOMAIN

from .conftest import CREDENTIALS, UNIQUE_ID

NEW_CREDENTIALS = {**CREDENTIALS, "password": "new-test-password"}
OTHER_ACCOUNT = {"username": "john.doe@example.com", "password": "test-password"}
ERRORS = pytest.mark.parametrize(
    ("exception", "error"),
    [
        (IntegrationBlueprintApiClientAuthenticationError("rejected"), "auth"),
        (IntegrationBlueprintApiClientCommunicationError("offline"), "connection"),
        (IntegrationBlueprintApiClientError("unexpected"), "unknown"),
    ],
)


async def _start_user_flow(hass):
    return await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )


async def _submit(hass, flow, user_input):
    result = await hass.config_entries.flow.async_configure(flow["flow_id"], user_input)
    await hass.async_block_till_done()
    return result


async def test_user_creates_the_entry(hass, get_post):
    flow = await _start_user_flow(hass)
    assert flow["type"] is FlowResultType.FORM
    result = await _submit(hass, flow, CREDENTIALS)
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == CREDENTIALS["username"]
    assert result["data"] == CREDENTIALS
    assert result["result"].unique_id == UNIQUE_ID


@ERRORS
async def test_user_recovers_from_an_error(hass, get_post, exception, error):
    flow = await _start_user_flow(hass)
    get_post.side_effect = exception
    result = await _submit(hass, flow, CREDENTIALS)
    assert result["errors"] == {"base": error}
    get_post.side_effect = None
    result = await _submit(hass, flow, CREDENTIALS)
    assert result["type"] is FlowResultType.CREATE_ENTRY


async def test_user_aborts_on_a_configured_account(hass, config_entry, get_post):
    result = await _submit(hass, await _start_user_flow(hass), CREDENTIALS)
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


async def test_validation_releases_its_session(hass, get_post):
    with patch(
        "custom_components.integration_blueprint.config_flow.async_create_clientsession"
    ) as create:
        await _submit(hass, await _start_user_flow(hass), CREDENTIALS)
    create.assert_called_once_with(hass, auto_cleanup=False)
    create.return_value.detach.assert_called_once_with()


@pytest.mark.parametrize(
    ("start", "reason"),
    [
        ("start_reauth_flow", "reauth_successful"),
        ("start_reconfigure_flow", "reconfigure_successful"),
    ],
)
async def test_new_credentials_reload_a_loaded_entry_once(
    hass, loaded_entry, get_post, start, reason
):
    flow = await getattr(loaded_entry, start)(hass)
    get_post.reset_mock()
    result = await _submit(hass, flow, NEW_CREDENTIALS)
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == reason
    assert loaded_entry.data == NEW_CREDENTIALS
    assert loaded_entry.state is ConfigEntryState.LOADED
    validation, *setups = get_post.await_args_list
    assert validation is not None
    assert len(setups) == 1


@pytest.mark.parametrize("start", ["start_reauth_flow", "start_reconfigure_flow"])
async def test_the_credentials_of_another_account_are_refused(
    hass, loaded_entry, get_post, start
):
    flow = await getattr(loaded_entry, start)(hass)
    result = await _submit(hass, flow, OTHER_ACCOUNT)
    assert result["reason"] == "unique_id_mismatch"
    assert loaded_entry.data == CREDENTIALS


@ERRORS
async def test_reauth_recovers_from_an_error(
    hass, loaded_entry, get_post, exception, error
):
    flow = await loaded_entry.start_reauth_flow(hass)
    get_post.side_effect = exception
    result = await _submit(hass, flow, NEW_CREDENTIALS)
    assert result["errors"] == {"base": error}
    get_post.side_effect = None
    result = await _submit(hass, flow, NEW_CREDENTIALS)
    assert result["reason"] == "reauth_successful"
