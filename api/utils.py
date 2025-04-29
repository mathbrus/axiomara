from typing import List, Dict
from sqlalchemy import inspect
from sqlalchemy.engine import Engine

def table_exists(engine: Engine, table_name: str) -> bool:
    """Check if a table exists in the database."""
    inspector = inspect(engine)
    return table_name in inspector.get_table_names()

def get_available_tables(engine: Engine, prefix: str = "") -> List[str]:
    """Get all available tables that match a given prefix."""
    inspector = inspect(engine)
    return [name for name in inspector.get_table_names() if name.startswith(prefix)]

def parse_ohlcv_tables(tables: List[str]) -> Dict[str, List[str]]:
    """Parse OHLCV table names into exchange and pair combinations."""
    result = {}
    for table in tables:
        _, exchange, pair = table.split(".", 2)
        if exchange not in result:
            result[exchange] = []
        result[exchange].append(pair)
    return result

def parse_performance_tables(tables: List[str]) -> List[Dict[str, str]]:
    """Parse performance table names into strategy, experiment, and trial combinations."""
    result = []
    for table in tables:
        parts = table.split(".")
        result.append({
            "strategy_name": parts[1],
            "experiment_id": parts[2],
            "trial_id": parts[3]
        })
    return result 