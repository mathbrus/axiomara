import os

from minio import Minio

from deepalpharesearch.strategy.strategy import Strategy
from shared.minio import load_strategy_from_minio


def get_strategy(strategy_name: str, minio_client: Minio) -> Strategy:
    """Load and return a strategy class based on configuration from MinIO.

    This function loads a strategy from MinIO storage and returns the strategy class.
    The strategy class must be a subclass of the base Strategy class.

    Args:
    ----
        strategy_name: The name of the strategy to load
        minio_client: The MinIO client to use to load the strategy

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

    bucket_name = os.environ.get("MINIO_STRATEGIES_BUCKET")

    strategy_class = load_strategy_from_minio(minio_client, bucket_name, strategy_name)
    return strategy_class
