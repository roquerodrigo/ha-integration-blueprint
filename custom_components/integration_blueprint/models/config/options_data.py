"""Options persisted on the config entry."""

from typing import TypedDict


class IntegrationBlueprintOptionsData(TypedDict, total=False):
    """Options persisted on the config entry."""

    scan_interval: int
