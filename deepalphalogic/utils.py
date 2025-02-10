from datetime import datetime, timezone

def iso8601_to_unix(iso_string):
    # Ensure 'Z' is replaced with '+00:00' for proper parsing
    if iso_string.endswith("Z"):
        iso_string = iso_string[:-1] + "+00:00"

    # Convert to datetime object with UTC timezone
    dt = datetime.fromisoformat(iso_string).astimezone(timezone.utc)

    # Convert to Unix timestamp in milliseconds
    return int(dt.timestamp() * 1000)