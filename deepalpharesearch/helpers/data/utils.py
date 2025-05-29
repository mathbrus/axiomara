from pathlib import Path


def maybe_create_path(path: str) -> str:
    path_obj = Path(path.parent)
    path_obj.mkdir(parents=True, exist_ok=True)

    return path
