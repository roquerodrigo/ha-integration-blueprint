"""Credentials persisted on the config entry."""

from typing import TypedDict


class IntegrationBlueprintConfigData(TypedDict):
    """Credentials persisted on the config entry."""

    username: str
    password: str
