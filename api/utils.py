"""Utility functions for the DeepAlpha Research API.

This module provides helper functions for database operations and data processing
used across various API endpoints.
"""

from typing import List, Dict
from sqlalchemy import inspect
from sqlalchemy.engine import Engine
from collections import defaultdict


def table_exists(engine: Engine, table_name: str) -> bool:
    """Check if a table exists in the database.

    Args:
        engine (Engine): SQLAlchemy engine instance.
        table_name (str): Name of the table to check.

    Returns:
        bool: True if the table exists, False otherwise.
    """
    inspector = inspect(engine)
    return table_name in inspector.get_table_names()


def get_available_tables(engine: Engine, prefix: str = "") -> List[str]:
    """Get all available tables that match a given prefix.

    Args:
        engine (Engine): SQLAlchemy engine instance.
        prefix (str, optional): Prefix to filter table names. Defaults to "".

    Returns:
        List[str]: List of table names that start with the given prefix.
    """
    inspector = inspect(engine)
    return [name for name in inspector.get_table_names() if name.startswith(prefix)]


def parse_ohlcv_tables(tables: List[str]) -> Dict[str, List[str]]:
    """Parse OHLCV table names into exchange and pair combinations.

    Args:
        tables (List[str]): List of OHLCV table names in the format 'ohlcv.exchange.pair'.

    Returns:
        Dict[str, List[str]]: Dictionary mapping each exchange to a list of its trading pairs.
    """
    result = defaultdict(list)
    for table in tables:
        _, exchange, pair = table.split(".", 2)
        result[exchange].append(pair)
    return dict(result)
