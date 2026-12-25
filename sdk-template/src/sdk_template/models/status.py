"""Status of the device."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Status:
    """Status of the device. A field it did not report is ``None``."""

    state: str | None
