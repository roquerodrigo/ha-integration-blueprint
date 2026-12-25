import pytest

from custom_components.integration_blueprint.api import (
    IntegrationBlueprintApiClientError,
)
from custom_components.integration_blueprint.api.parsers import parse_post
from custom_components.integration_blueprint.models import IntegrationBlueprintPost


def test_a_post():
    payload = {"id": 7, "title": "Hello", "body": "ignored"}
    assert parse_post(payload) == IntegrationBlueprintPost(identifier=7, title="Hello")


def test_a_missing_title_is_none():
    assert parse_post({"id": 7}).title is None


@pytest.mark.parametrize(
    "payload", [None, [], "text", {}, {"id": "7"}, {"id": 7, "title": 1}]
)
def test_an_unexpected_payload(payload):
    with pytest.raises(IntegrationBlueprintApiClientError, match="Failed to parse"):
        parse_post(payload)
