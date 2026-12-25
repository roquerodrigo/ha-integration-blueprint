import json

from custom_components.integration_blueprint.diagnostics import (
    async_get_config_entry_diagnostics,
)

from .conftest import CREDENTIALS, POST


async def test_diagnostics_hold_no_identifier(hass, loaded_entry):
    diagnostics = await async_get_config_entry_diagnostics(hass, loaded_entry)
    assert diagnostics["post"] == {"identifier": 1, "title": POST.title}
    dump = json.dumps(diagnostics)
    assert not [value for value in CREDENTIALS.values() if value in dump]
