from homeassistant.const import STATE_UNKNOWN
from homeassistant.helpers import entity_registry as er

from custom_components.integration_blueprint.models import IntegrationBlueprintPost

from ..conftest import POST


async def test_state_and_identity(hass, loaded_entry):
    [entity] = er.async_entries_for_config_entry(
        er.async_get(hass), loaded_entry.entry_id
    )
    assert entity.unique_id == f"{loaded_entry.entry_id}_title"
    state = hass.states.get(entity.entity_id)
    assert state.state == POST.title
    assert state.attributes["attribution"]
    assert state.attributes["icon"] == "mdi:format-quote-close"


async def test_a_post_without_a_title_is_unknown(hass, loaded_entry):
    coordinator = loaded_entry.runtime_data.coordinator
    coordinator.async_set_updated_data(IntegrationBlueprintPost(1, None))
    await hass.async_block_till_done()
    [state] = hass.states.async_all("sensor")
    assert state.state == STATE_UNKNOWN
