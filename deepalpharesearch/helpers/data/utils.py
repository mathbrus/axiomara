from pathlib import Path


def maybe_create_path(path: str) -> str:
    """
    Create a directory path if it doesn't exist.

    This function ensures that the parent directory of the given path
    exists, creating it if necessary. It's useful for ensuring that
    output directories are available before writing files.

    Args:
    ----
        path : The path to create. Can be a file or directory path.

    Returns:
    -------
        The original path string.

    Example:
    -------
        >>> maybe_create_path("data/output/results.csv")
        'data/output/results.csv'
        >>> # This will create the 'data/output' directory if it doesn't exist

    Note:
    ----
        The function creates all necessary parent directories using
        parents=True and doesn't raise an error if the path already
        exists (exist_ok=True).
    """
    path_obj = Path(path.parent)
    path_obj.mkdir(parents=True, exist_ok=True)

    return path
