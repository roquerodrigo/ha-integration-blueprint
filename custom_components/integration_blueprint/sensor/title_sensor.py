"""Sensor with the title of the latest post."""

from homeassistant.components.sensor import SensorEntity

from ..entities import IntegrationBlueprintEntity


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
        """Return the title, or ``None`` when the post has none."""
        return self.coordinator.data.title
