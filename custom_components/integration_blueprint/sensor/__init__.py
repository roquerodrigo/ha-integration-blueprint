"""Sensor platform for integration_blueprint."""

from typing import TYPE_CHECKING

from .title_sensor import IntegrationBlueprintTitleSensor

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

    from ..models import IntegrationBlueprintConfigEntry

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,  # noqa: ARG001 -- part of the signature Home Assistant calls
    entry: IntegrationBlueprintConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the sensors of an entry."""
    async_add_entities(
        [IntegrationBlueprintTitleSensor(entry.runtime_data.coordinator)]
    )
