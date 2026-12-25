"""Parser of the device status."""

from collections.abc import Mapping
from typing import TYPE_CHECKING

from sdk_template.exceptions import SdkTemplateError
from sdk_template.models import Status

if TYPE_CHECKING:
    from sdk_template.models import JsonValue


def parse_status(payload: JsonValue) -> Status:
    """Return the status in a payload; a missing state is ``None``."""
    if not isinstance(payload, Mapping):
        message = "Failed to parse status: not an object"
        raise SdkTemplateError(message)
    state = payload.get("state")
    if not isinstance(state, str | None):
        message = "Failed to parse status: unexpected type of state"
        raise SdkTemplateError(message)
    return Status(state=state)
