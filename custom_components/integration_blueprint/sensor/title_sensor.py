"""Sensor with the title of the latest post."""

from typing import TYPE_CHECKING

from homeassistant.components.sensor import SensorEntity

from ..entities import IntegrationBlueprintEntity

if TYPE_CHECKING:
    from ..models import IntegrationBlueprintPost


class IntegrationBlueprintTitleSensor(IntegrationBlueprintEntity, SensorEntity):
    """Title of the latest post."""

    _attr_icon = "mdi:format-quote-close"
    _attr_translation_key = "title"

    @property
    def unique_id(self) -> str:
        """Return a unique id derived from the config entry id."""
        return f"{self.coordinator.config_entry.entry_id}_title"

    @property
    def native_value(self) -> str | None:
        """
        Return the title, or ``None`` before the first successful refresh.

        ``coordinator.data`` is typed as the post, but holds ``None`` until then.
        """
        post: IntegrationBlueprintPost | None = self.coordinator.data
        return None if post is None else post.title
