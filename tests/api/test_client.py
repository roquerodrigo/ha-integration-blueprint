import asyncio
import traceback

import aiohttp
import pytest
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from custom_components.integration_blueprint.api import (
    IntegrationBlueprintApiClient,
    IntegrationBlueprintApiClientAuthenticationError,
    IntegrationBlueprintApiClientCommunicationError,
    IntegrationBlueprintApiClientError,
)
from custom_components.integration_blueprint.api import client as client_module
from custom_components.integration_blueprint.api.client import API_BASE_URL
from custom_components.integration_blueprint.models import IntegrationBlueprintPost

URL = f"{API_BASE_URL}/posts/1"


@pytest.fixture
def client(hass, aioclient_mock) -> IntegrationBlueprintApiClient:
    return IntegrationBlueprintApiClient(
        "jane.doe", "test-password", async_get_clientsession(hass)
    )


async def test_get_post(client, aioclient_mock):
    aioclient_mock.get(URL, json={"id": 1, "title": "Hello"})
    assert await client.async_get_post() == IntegrationBlueprintPost(1, "Hello")


@pytest.mark.parametrize(
    ("answer", "error", "message"),
    [
        (
            {"status": 401},
            IntegrationBlueprintApiClientAuthenticationError,
            "credentials rejected",
        ),
        (
            {"status": 403},
            IntegrationBlueprintApiClientAuthenticationError,
            "credentials rejected",
        ),
        (
            {"status": 404},
            IntegrationBlueprintApiClientCommunicationError,
            "HTTP 404",
        ),
        (
            {"status": 503},
            IntegrationBlueprintApiClientCommunicationError,
            "HTTP 503",
        ),
        (
            {"exc": aiohttp.ServerDisconnectedError()},
            IntegrationBlueprintApiClientCommunicationError,
            "ServerDisconnectedError",
        ),
        ({"text": "<html>"}, IntegrationBlueprintApiClientError, "not JSON"),
        ({"json": []}, IntegrationBlueprintApiClientError, "not an object"),
    ],
)
async def test_failures(client, aioclient_mock, answer, error, message):
    aioclient_mock.get(URL, **answer)
    with pytest.raises(IntegrationBlueprintApiClientError, match=message) as raised:
        await client.async_get_post()
    assert type(raised.value) is error


async def test_a_request_that_is_never_answered(client, aioclient_mock, monkeypatch):
    async def _never_answer(*_args):
        await asyncio.Event().wait()

    monkeypatch.setattr(client_module, "REQUEST_TIMEOUT_SECONDS", 0.01)
    aioclient_mock.get(URL, side_effect=_never_answer)
    with pytest.raises(
        IntegrationBlueprintApiClientCommunicationError, match=r"no answer in 0\.01 s"
    ):
        async with asyncio.timeout(1):
            await client.async_get_post()


async def test_the_traceback_does_not_quote_the_request(client, aioclient_mock):
    aioclient_mock.get(URL, exc=aiohttp.ClientError(f"GET {URL}?key=test-secret"))
    with pytest.raises(IntegrationBlueprintApiClientCommunicationError) as raised:
        await client.async_get_post()
    assert "test-secret" not in "".join(traceback.format_exception(raised.value))
