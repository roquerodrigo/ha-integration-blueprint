"""HTTP client for the sample API."""

import asyncio
from http import HTTPStatus
from typing import TYPE_CHECKING

import aiohttp

from .exceptions import (
    IntegrationBlueprintApiClientAuthenticationError,
    IntegrationBlueprintApiClientCommunicationError,
    IntegrationBlueprintApiClientError,
)
from .parsers import parse_post

if TYPE_CHECKING:
    from ..models import IntegrationBlueprintPost, JsonValue

API_BASE_URL = "https://jsonplaceholder.typicode.com"
REQUEST_TIMEOUT_SECONDS = 10


class IntegrationBlueprintApiClient:
    """Sample API client. Replace it with your real one."""

    def __init__(
        self,
        username: str,
        password: str,
        session: aiohttp.ClientSession,
    ) -> None:
        """Initialize the client without connecting."""
        self._headers = {"Authorization": aiohttp.encode_basic_auth(username, password)}
        self._session = session

    async def async_get_post(self) -> IntegrationBlueprintPost:
        """Return the sample post."""
        return parse_post(await self._async_get("/posts/1"))

    async def _async_get(self, path: str) -> JsonValue:
        """
        Return the JSON body of a request.

        The errors name the path and never the full URL, and they are raised
        ``from None``: HTTP libraries quote the request in their messages, and a
        credential in it would reach the log through the traceback.
        """
        try:
            async with (
                asyncio.timeout(REQUEST_TIMEOUT_SECONDS),
                self._session.get(
                    f"{API_BASE_URL}{path}", headers=self._headers
                ) as response,
            ):
                if response.status in (HTTPStatus.UNAUTHORIZED, HTTPStatus.FORBIDDEN):
                    msg = f"Failed to fetch {path}: credentials rejected"
                    raise IntegrationBlueprintApiClientAuthenticationError(msg)
                if response.status >= HTTPStatus.BAD_REQUEST:
                    msg = f"Failed to fetch {path}: HTTP {response.status}"
                    raise IntegrationBlueprintApiClientCommunicationError(msg)
                body: JsonValue = await response.json()
                return body
        except TimeoutError:
            msg = f"Failed to fetch {path}: no answer in {REQUEST_TIMEOUT_SECONDS} s"
            raise IntegrationBlueprintApiClientCommunicationError(msg) from None
        except aiohttp.ContentTypeError, ValueError:
            msg = f"Failed to fetch {path}: the answer is not JSON"
            raise IntegrationBlueprintApiClientError(msg) from None
        except aiohttp.ClientError as exception:
            msg = f"Failed to fetch {path}: {type(exception).__name__}"
            raise IntegrationBlueprintApiClientCommunicationError(msg) from None
