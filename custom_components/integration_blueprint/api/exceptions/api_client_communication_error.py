"""Communication error raised by the API client."""

from .api_client_error import IntegrationBlueprintApiClientError


class IntegrationBlueprintApiClientCommunicationError(
    IntegrationBlueprintApiClientError,
):
    """Exception to indicate a communication error."""
