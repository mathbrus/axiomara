"""Database session management for the DeepAlpha Research API.

This module provides centralized database session management that can be imported
by endpoint modules in each category folder. It handles database connection,
session creation, and provides utility functions for database operations.
"""

import logging
from collections import defaultdict
from contextlib import contextmanager
from typing import Generator, List, Dict

from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker, Session

from api.db_config import DB_URL

logger = logging.getLogger(__name__)

# Create database engine and session factory
engine = create_engine(DB_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@contextmanager
def get_db_session() -> Generator[Session, None, None]:
    """Context manager for database sessions.

    Provides a database session that is automatically closed when the context
    exits, ensuring proper resource cleanup.

    Yields:
    ------
        Session: A database session instance.

    Example:
    -------
        with get_db_session() as session:
            result = session.query(SomeModel).all()
            return result

    """
    session = SessionLocal()
    try:
        yield session
    except Exception as e:
        logger.error(f"Database session error: {str(e)}")
        session.rollback()
        raise
    finally:
        session.close()


def table_exists(table_name: str) -> bool:
    """Check if a table exists in the database.

    Args:
    ----
        table_name: Name of the table to check.

    Returns:
    -------
        bool: True if the table exists, False otherwise.

    """
    try:
        inspector = inspect(engine)
        return table_name in inspector.get_table_names()
    except Exception as e:
        logger.error(f"Error checking if table exists: {str(e)}")
        return False


def get_available_tables(prefix: str = None) -> List[str]:
    """Get list of available tables in the database.

    Args:
    ----
        prefix: Optional prefix to filter tables by name.

    Returns:
    -------
        List[str]: List of table names matching the prefix.

    """
    try:
        inspector = inspect(engine)
        table_names = inspector.get_table_names()

        if prefix:
            return [name for name in table_names if name.startswith(prefix)]
        else:
            return table_names
    except Exception as e:
        logger.error(f"Error getting available tables: {str(e)}")
        return []


def parse_ohlcv_tables(tables: List[str]) -> Dict[str, List[str]]:
    """Parse OHLCV table names into exchange and pair combinations.

    Args:
    ----
        tables: List of OHLCV table names in the format 'ohlcv.exchange.pair'.

    Returns:
    -------
        Dictionary mapping each exchange to a list of its trading pairs.

    """
    result = defaultdict(list)
    for table in tables:
        _, exchange, pair = table.split(".", 2)
        result[exchange].append(pair)
    return dict(result)
