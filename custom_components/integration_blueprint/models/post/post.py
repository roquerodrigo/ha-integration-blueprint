"""Post of the sample API."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class IntegrationBlueprintPost:
    """Post of the sample API."""

    identifier: int
    title: str | None
