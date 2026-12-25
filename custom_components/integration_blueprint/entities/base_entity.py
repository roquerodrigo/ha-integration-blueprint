"""Base entity for integration_blueprint."""

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from ..const import ATTRIBUTION, DOMAIN
from ..coordinators import IntegrationBlueprintPostCoordinator


class IntegrationBlueprintEntity(
    CoordinatorEntity[IntegrationBlueprintPostCoordinator]
):
    """Base entity for Integration Blueprint."""

    _attr_attribution = ATTRIBUTION
    _attr_has_entity_name = True

    @property
    def device_info(self) -> DeviceInfo:
        """Return the single device of the entry."""
        return DeviceInfo(
            identifiers={(DOMAIN, self.coordinator.config_entry.entry_id)},
            name="Integration Blueprint",
            manufacturer="Integration Blueprint",
        )
