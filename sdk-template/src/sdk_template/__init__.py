"""
Public surface of the SDK.

Everything a consumer is meant to import is re-exported here, so the module
layout stays free to change without breaking the integration that depends on
it.
"""

from sdk_template.client import SdkTemplateClient
from sdk_template.exceptions import (
    SdkTemplateAuthenticationError,
    SdkTemplateConnectionError,
    SdkTemplateError,
)
from sdk_template.models import Status

__all__ = [
    "SdkTemplateAuthenticationError",
    "SdkTemplateClient",
    "SdkTemplateConnectionError",
    "SdkTemplateError",
    "Status",
]
