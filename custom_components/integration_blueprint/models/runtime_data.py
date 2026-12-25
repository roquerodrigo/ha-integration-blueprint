"""Runtime data stored on the config entry."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry

    from ..coordinators import IntegrationBlueprintPostCoordinator


@dataclass(frozen=True, slots=True)
class IntegrationBlueprintData:
    """What a loaded entry of Integration Blueprint holds."""

    coordinator: IntegrationBlueprintPostCoordinator


type IntegrationBlueprintConfigEntry = ConfigEntry[IntegrationBlueprintData]
