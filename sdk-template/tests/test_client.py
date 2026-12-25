import traceback
from unittest.mock import AsyncMock, MagicMock

import aiohttp
import pytest

from sdk_template import (
    SdkTemplateAuthenticationError,
    SdkTemplateClient,
    SdkTemplateConnectionError,
    SdkTemplateError,
    Status,
)


def _session(payload=None, status=200, side_effect=None):
    response = MagicMock(status=status, json=AsyncMock(return_value=payload))
    session = MagicMock(close=AsyncMock())
    session.get.return_value.__aenter__.return_value = response
    session.get.side_effect = side_effect
    return session


def _client(session) -> SdkTemplateClient:
    return SdkTemplateClient(
        base_url="https://example.com", api_key="key", session=session
    )


async def test_get_status_returns_the_model():
    client = _client(_session(payload={"state": "on"}))
    assert await client.async_get_status() == Status(state="on")


async def test_unauthorized_raises_authentication_error():
    client = _client(_session(status=401))
    with pytest.raises(SdkTemplateAuthenticationError):
        await client.async_get_status()


async def test_client_error_raises_connection_error():
    client = _client(_session(side_effect=aiohttp.ClientError("boom")))
    with pytest.raises(SdkTemplateConnectionError):
        await client.async_get_status()


async def test_timeout_raises_connection_error():
    client = _client(_session(side_effect=TimeoutError))
    with pytest.raises(SdkTemplateConnectionError):
        await client.async_get_status()


async def test_server_error_raises_connection_error():
    client = _client(_session(status=503))
    with pytest.raises(SdkTemplateConnectionError, match="HTTP 503"):
        await client.async_get_status()


async def test_an_answer_that_is_not_json_raises_the_base_error():
    session = _session()
    response = session.get.return_value.__aenter__.return_value
    response.json.side_effect = ValueError
    with pytest.raises(SdkTemplateError, match="not JSON"):
        await _client(session).async_get_status()


async def test_authentication_error_is_not_rewrapped():
    client = _client(_session(status=403))
    with pytest.raises(SdkTemplateAuthenticationError):
        await client.async_get_status()


async def test_close_leaves_a_session_it_did_not_create_alone():
    session = _session()
    client = _client(session)
    await client.async_close()
    session.close.assert_not_awaited()


async def test_context_manager_closes_its_own_session():
    client = SdkTemplateClient(base_url="https://example.com", api_key="key")
    async with client:
        pass
    assert client._session is None


async def test_the_traceback_does_not_quote_the_request():
    error = aiohttp.ClientError("GET https://example.com/status?api_key=test-secret")
    with pytest.raises(SdkTemplateConnectionError) as raised:
        await _client(_session(side_effect=error)).async_get_status()
    assert "test-secret" not in "".join(traceback.format_exception(raised.value))


@pytest.mark.live
async def test_reaches_the_real_device():
    async with SdkTemplateClient(
        base_url="https://example.com", api_key="key"
    ) as client:
        assert await client.async_get_status()
