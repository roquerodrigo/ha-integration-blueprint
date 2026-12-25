import pytest

from sdk_template import SdkTemplateError, Status
from sdk_template.parsers import parse_status


def test_a_status():
    assert parse_status({"state": "on"}) == Status(state="on")


def test_a_missing_state_is_none():
    assert parse_status({}).state is None


@pytest.mark.parametrize("payload", [None, [], "text", {"state": 1}])
def test_an_unexpected_payload(payload):
    with pytest.raises(SdkTemplateError, match="Failed to parse status"):
        parse_status(payload)
