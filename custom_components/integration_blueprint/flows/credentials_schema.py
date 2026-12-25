"""Form schema of the credentials."""

import probatio
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.helpers import selector


def build_credentials_schema(default_username: str | None = None) -> probatio.Schema:
    """Return the username and password form, optionally with a username filled in."""
    return probatio.Schema(
        {
            probatio.Required(
                CONF_USERNAME,
                default=probatio.UNDEFINED
                if default_username is None
                else default_username,
            ): selector.TextSelector(
                selector.TextSelectorConfig(type=selector.TextSelectorType.TEXT),
            ),
            probatio.Required(CONF_PASSWORD): selector.TextSelector(
                selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD),
            ),
        },
    )
