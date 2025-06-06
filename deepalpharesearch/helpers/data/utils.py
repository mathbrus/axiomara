from pathlib import Path


def maybe_create_path(path: str) -> str:
    """Create a directory path if it doesn't exist.

    Args:
    ----
        path: The path to create.

    Returns:
    -------
        str: The original path string.

    """
    path_obj = Path(path.parent)
    path_obj.mkdir(parents=True, exist_ok=True)

    return path
