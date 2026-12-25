"""Sample asynchronous client. Replace it with the real one."""

import asyncio
from http import HTTPStatus
from typing import TYPE_CHECKING, Self

import aiohttp

from sdk_template.exceptions import (
    SdkTemplateAuthenticationError,
    SdkTemplateConnectionError,
    SdkTemplateError,
)
from sdk_template.parsers import parse_status

if TYPE_CHECKING:
    from types import TracebackType

    from sdk_template.models import JsonValue, Status

_REQUEST_TIMEOUT_SECONDS = 10


class SdkTemplateClient:
    """
    Talks to the upstream API and returns the models of the SDK.

    The client owns no Home Assistant concept on purpose. Accepting an external
    ``aiohttp.ClientSession`` is what lets the integration hand over Home
    Assistant's shared session instead of leaking one per config entry.
    """

    def __init__(
        self,
        base_url: str,
        api_key: str,
        session: aiohttp.ClientSession | None = None,
    ) -> None:
        """Store the credentials and adopt the session, if one was given."""
        self._base_url = base_url.rstrip("/")
        self._api_key = api_key
        self._session = session
        self._owns_session = session is None

    async def __aenter__(self) -> Self:
        """Enter the context manager."""
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Close the session, but only the one this client created itself."""
        await self.async_close()

    async def async_close(self) -> None:
        """
        Release the session this client created.

        A session handed in from outside belongs to the caller and is left
        alone; closing it would break every other user of it.
        """
        if self._owns_session and self._session is not None:
            await self._session.close()
            self._session = None

    async def async_get_status(self) -> Status:
        """Read the current device status."""
        return parse_status(await self._async_get("/status"))

    async def _async_get(self, path: str) -> JsonValue:
        """
        Return the JSON body of a request.

        The errors name the path and never the full URL, and they are raised
        ``from None``: HTTP libraries quote the request in their messages, and
        the consumer logs whatever the SDK raises.
        """
        if self._session is None:
            self._session = aiohttp.ClientSession()
        headers = {"Authorization": f"Bearer {self._api_key}"}
        try:
            async with (
                asyncio.timeout(_REQUEST_TIMEOUT_SECONDS),
                self._session.get(
                    f"{self._base_url}{path}", headers=headers
                ) as response,
            ):
                if response.status in (HTTPStatus.UNAUTHORIZED, HTTPStatus.FORBIDDEN):
                    message = f"Failed to fetch {path}: credentials rejected"
                    raise SdkTemplateAuthenticationError(message)
                if response.status >= HTTPStatus.BAD_REQUEST:
                    message = f"Failed to fetch {path}: HTTP {response.status}"
                    raise SdkTemplateConnectionError(message)
                body: JsonValue = await response.json()
                return body
        except TimeoutError:
            message = (
                f"Failed to fetch {path}: no answer in {_REQUEST_TIMEOUT_SECONDS} s"
            )
            raise SdkTemplateConnectionError(message) from None
        except aiohttp.ContentTypeError, ValueError:
            message = f"Failed to fetch {path}: the answer is not JSON"
            raise SdkTemplateError(message) from None
        except aiohttp.ClientError as exception:
            message = f"Failed to fetch {path}: {type(exception).__name__}"
            raise SdkTemplateConnectionError(message) from None
