"""Coordinator that polls the sample post."""

from typing import TYPE_CHECKING

from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import (
    DataUpdateCoordinator,
    UpdateFailed,
    UpdateFailedUnreachable,
)
from homeassistant.util import dt as dt_util

from ..api import (
    IntegrationBlueprintApiClientAuthenticationError,
    IntegrationBlueprintApiClientCommunicationError,
    IntegrationBlueprintApiClientError,
)
from ..const import DOMAIN, FAILURE_GRACE_PERIOD, LOGGER

if TYPE_CHECKING:
    from datetime import datetime, timedelta

    from homeassistant.core import HomeAssistant

    from ..api import IntegrationBlueprintApiClient
    from ..models import IntegrationBlueprintConfigEntry, IntegrationBlueprintPost


class IntegrationBlueprintPostCoordinator(
    DataUpdateCoordinator["IntegrationBlueprintPost"]
):
    """Poll the post and ride out short outages."""

    config_entry: IntegrationBlueprintConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: IntegrationBlueprintConfigEntry,
        client: IntegrationBlueprintApiClient,
        scan_interval: timedelta,
    ) -> None:
        """Initialize the coordinator with the polling interval of the entry."""
        super().__init__(
            hass=hass,
            logger=LOGGER,
            config_entry=config_entry,
            name=DOMAIN,
            update_interval=scan_interval,
            always_update=False,
        )
        self._client = client
        self._first_failure_at: datetime | None = None

    async def _async_update_data(self) -> IntegrationBlueprintPost:
        """Fetch the post, tolerating outages shorter than the grace period."""
        try:
            post = await self._client.async_get_post()
        except IntegrationBlueprintApiClientAuthenticationError as exception:
            raise ConfigEntryAuthFailed(
                translation_domain=DOMAIN,
                translation_key="invalid_auth",
            ) from exception
        except IntegrationBlueprintApiClientError as exception:
            return self._last_known_or_raise(exception)
        self._first_failure_at = None
        LOGGER.debug("Fetched post %s", post.identifier)
        return post

    def _last_known_or_raise(
        self, exception: IntegrationBlueprintApiClientError
    ) -> IntegrationBlueprintPost:
        """
        Serve the last known post while the outage is short.

        A single failed poll of a remote API is usually a blip, and raising at
        once would mark every entity unavailable, break the automations that read
        them and undo itself one poll later. Before the first successful refresh
        there is nothing to serve, and an authentication error never gets here.
        """
        now = dt_util.utcnow()
        if self._first_failure_at is None:
            self._first_failure_at = now
        last_known: IntegrationBlueprintPost | None = self.data
        if (
            last_known is not None
            and now - self._first_failure_at < FAILURE_GRACE_PERIOD
        ):
            LOGGER.debug("Serving the last known post: %s", exception)
            return last_known
        # An unreachable service is logged as information, anything else as an error.
        failure = (
            UpdateFailedUnreachable
            if isinstance(exception, IntegrationBlueprintApiClientCommunicationError)
            else UpdateFailed
        )
        raise failure(
            translation_domain=DOMAIN,
            translation_key="update_failed",
            translation_placeholders={"error": str(exception)},
        ) from exception
