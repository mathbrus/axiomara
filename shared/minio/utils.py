import os
import tempfile

from shared.minio.operations import download_file

OBJECT_STORE_STRATEGIES_DIR = os.environ["OBJECT_STORE_STRATEGIES_DIR"]


def read_strategy_from_object_store_as_text(
    strategy_name: str,
    version: str,
) -> str:
    """Read a strategy file found in the object store and return the code as text.

    Args:
    ----
        strategy_name: The name of the strategy
        version: The version of the strategy

    Returns:
    -------
        The code as text

    """
    strategy_path = (
        f"{OBJECT_STORE_STRATEGIES_DIR}/{strategy_name}/{version}/implementation.py"
    )
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=True) as temp_file:
        download_file(strategy_path, temp_file.name)
        with open(temp_file.name, "r") as file:
            return file.read()


def read_local_strategy_as_text(strategy_path: str) -> str:
    """Read a strategy file found in the local filesystem and return the code as text.

    Args:
    ----
        strategy_path: The path to the strategy file

    Returns:
    -------
        The code as text

    Raises:
    ------
        FileNotFoundError: If the strategy file doesn't exist

    """
    implementation_path = os.path.join(strategy_path, "implementation.py")
    if not os.path.exists(implementation_path):
        raise FileNotFoundError(f"Strategy file not found at {implementation_path}")

    with open(implementation_path, "r") as file:
        return file.read()
