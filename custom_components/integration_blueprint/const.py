"""Constants for integration_blueprint."""

from datetime import timedelta
from logging import Logger, getLogger

LOGGER: Logger = getLogger(__package__)

DOMAIN = "integration_blueprint"
ATTRIBUTION = "Data provided by https://jsonplaceholder.typicode.com/"

DEFAULT_SCAN_INTERVAL_SECONDS = 300
MIN_SCAN_INTERVAL_SECONDS = 30
FAILURE_GRACE_PERIOD = timedelta(minutes=5)
