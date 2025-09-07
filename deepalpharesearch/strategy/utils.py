import os

from deepalpharesearch.strategy.strategy import Strategy
from shared.minio.strategy import load_strategy_from_minio


def load_strategy_class(strategy_name: str) -> Strategy:
    """Load and return a strategy class based on configuration from MinIO.

    This function loads a strategy from MinIO storage and returns the strategy class.
    The strategy class must be a subclass of the base Strategy class.

    Args:
    ----
        strategy_name: The name of the strategy to load

    Returns:
    -------
        The strategy class (not an instance)

    Raises:
    ------
        ValueError: If required configuration is missing
        S3Error: If there's an error during MinIO operations
        ImportError: If the strategy cannot be imported
        AttributeError: If the strategy class cannot be found

    """
    # Extract configuration
    if not strategy_name:
        raise ValueError("'name' is required in configuration")

    strategy_class = load_strategy_from_minio(strategy_name)
    return strategy_class

def read_local_strategy_as_text(strategy_path: str) -> str:
    """
    Read a strategy file found in the local filesystem and return the code as text.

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