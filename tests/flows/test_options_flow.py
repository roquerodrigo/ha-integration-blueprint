from homeassistant.config_entries import ConfigEntryState
from homeassistant.data_entry_flow import FlowResultType

from custom_components.integration_blueprint.const import DEFAULT_SCAN_INTERVAL_SECONDS


async def test_the_form_starts_with_the_default(hass, loaded_entry):
    result = await hass.config_entries.options.async_init(loaded_entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    assert result["data_schema"]({}) == {"scan_interval": DEFAULT_SCAN_INTERVAL_SECONDS}


async def test_a_new_interval_reloads_the_entry_once(hass, loaded_entry, get_post):
    flow = await hass.config_entries.options.async_init(loaded_entry.entry_id)
    get_post.reset_mock()
    result = await hass.config_entries.options.async_configure(
        flow["flow_id"], {"scan_interval": 60.0}
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert loaded_entry.options == {"scan_interval": 60}
    assert loaded_entry.state is ConfigEntryState.LOADED
    assert loaded_entry.runtime_data.coordinator.update_interval.total_seconds() == 60
    get_post.assert_awaited_once()
