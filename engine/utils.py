import secrets
from collections import defaultdict
from datetime import datetime, timezone


class NestedDict(defaultdict):
    """A 2-level defaultdict implementation for 2-level data storage."""

    def __init__(self):
        """Initialize a 2-level defaultdict."""
        super().__init__(dict)  # second level is just a plain dict


def iso8601_to_unix(iso_string: str) -> int:
    """Convert an ISO 8601 formatted string to Unix timestamp in milliseconds.

    Args:
    ----
        iso_string: ISO 8601 formatted string (e.g., "2024-01-01T00:00:00Z").

    Returns:
    -------
        Unix timestamp in milliseconds.

    """
    # Ensure 'Z' is replaced with '+00:00' for proper parsing
    if iso_string.endswith("Z"):
        iso_string = iso_string[:-1] + "+00:00"

    # Convert to datetime object with UTC timezone
    dt = datetime.fromisoformat(iso_string).astimezone(timezone.utc)

    # Convert to Unix timestamp in milliseconds
    return int(dt.timestamp() * 1000)


def unix_to_iso8601(unix_ms: int) -> str:
    """Convert a Unix timestamp in milliseconds to ISO 8601 formatted string.

    Args:
    ----
        unix_ms: Unix timestamp in milliseconds.

    Returns:
    -------
        ISO 8601 formatted string (e.g., "2024-01-01T00:00:00Z").

    """
    # Convert milliseconds to seconds
    unix_seconds = unix_ms / 1000

    # Create a datetime object in UTC
    dt = datetime.fromtimestamp(unix_seconds, tz=timezone.utc)

    # Return ISO 8601 string ending with 'Z'
    return dt.isoformat().replace("+00:00", "Z")


def candle_interval_to_unix(candle_interval: str) -> int:
    """Convert a candle interval to a Unix timestamp in milliseconds.

    Args:
    ----
        candle_interval: Candle interval string (e.g., "1m" for 1 minute,
            "1h" for 1 hour).

    Returns:
    -------
        Timestamp in milliseconds.

    Raises:
    ------
        ValueError: If the candle interval format is invalid.

    """
    time_unit = candle_interval[-1]
    time_value = int(candle_interval[:-1])

    if time_unit == "m":
        return time_value * 60 * 1000
    elif time_unit == "h":
        return time_value * 60 * 60 * 1000
    elif time_unit == "d":
        return time_value * 24 * 60 * 60 * 1000
    elif time_unit == "w":
        return time_value * 7 * 24 * 60 * 60 * 1000
    elif time_unit == "M":
        return time_value * 30 * 24 * 60 * 60 * 1000  # Approximate month
    raise ValueError(f"Invalid candle interval: {candle_interval}")


def datetime_to_unix(dt: datetime) -> int:
    """Convert a datetime object to Unix timestamp in milliseconds.

    Args:
    ----
        dt: Datetime object.

    Returns:
    -------
        Unix timestamp in milliseconds.

    """
    return int(dt.timestamp() * 1000)


def generate_random_id(length: int = 16) -> str:
    """Generate a random string ID.

    Args:
    ----
        length: Length of the ID in characters. Defaults to 16.

    Returns:
    -------
        A random hex string of the specified length.

    """
    return secrets.token_hex(length // 2)


def int_timestamp_to_datetime(timestamp: int) -> datetime:
    """Convert a Unix timestamp in milliseconds to a datetime object.

    Args:
    ----
        timestamp: Unix timestamp in milliseconds.

    Returns:
    -------
        Datetime object in UTC timezone.

    """
    return datetime.fromtimestamp(timestamp / 1000)


def datetime_to_int_timestamp(dt: datetime) -> int:
    """Convert a datetime object to Unix timestamp in milliseconds.

    Args:
    ----
        dt: Datetime object.

    Returns:
    -------
        Unix timestamp in milliseconds.

    """
    return int(dt.timestamp() * 1000)
