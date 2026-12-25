"""Parser of a post."""

from collections.abc import Mapping
from typing import TYPE_CHECKING

from ...models import IntegrationBlueprintPost
from ..exceptions import IntegrationBlueprintApiClientError

if TYPE_CHECKING:
    from ...models import JsonValue


def parse_post(payload: JsonValue) -> IntegrationBlueprintPost:
    """Return the post in an API payload; a missing title is ``None``."""
    if not isinstance(payload, Mapping):
        msg = "Failed to parse post: not an object"
        raise IntegrationBlueprintApiClientError(msg)
    identifier = payload.get("id")
    title = payload.get("title")
    if not isinstance(identifier, int) or not isinstance(title, str | None):
        msg = "Failed to parse post: unexpected field type"
        raise IntegrationBlueprintApiClientError(msg)
    return IntegrationBlueprintPost(identifier=identifier, title=title)
