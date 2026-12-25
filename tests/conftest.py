from typing import TYPE_CHECKING
from unittest.mock import AsyncMock, patch

import pytest
from pytest_homeassistant.common import MockConfigEntry

from custom_components.integration_blueprint.const import DOMAIN
from custom_components.integration_blueprint.models import IntegrationBlueprintPost

if TYPE_CHECKING:
    from collections.abc import Generator

POST = IntegrationBlueprintPost(identifier=1, title="A sample title")
CREDENTIALS = {"username": "jane.doe@example.com", "password": "test-password"}
UNIQUE_ID = "jane_doe_example_com"


@pytest.fixture(autouse=True)
def fail_on_deprecated_usage(caplog) -> Generator:
    yield
    assert not [
        record.getMessage()
        for phase in ("setup", "call")
        for record in caplog.get_records(phase)
        if record.name == "homeassistant.helpers.frame"
    ]


@pytest.fixture
def get_post() -> Generator:
    """Replace the only request of the client, everywhere it is used."""
    with patch(
        "custom_components.integration_blueprint.api.client"
        ".IntegrationBlueprintApiClient.async_get_post",
        AsyncMock(return_value=POST),
    ) as mock:
        yield mock


@pytest.fixture
def config_entry(hass) -> MockConfigEntry:
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="jane.doe@example.com",
        data=CREDENTIALS,
        unique_id=UNIQUE_ID,
    )
    entry.add_to_hass(hass)
    return entry


@pytest.fixture
async def loaded_entry(hass, config_entry, get_post) -> MockConfigEntry:
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    return config_entry
