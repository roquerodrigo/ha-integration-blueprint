"""Error raised when the device or service cannot be reached."""

from sdk_template.exceptions.sdk_template_error import SdkTemplateError


class SdkTemplateConnectionError(SdkTemplateError):
    """The request never completed: timeout, DNS, refused connection."""
