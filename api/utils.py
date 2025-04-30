from typing import List, Dict
from sqlalchemy import inspect
from sqlalchemy.engine import Engine
from collections import defaultdict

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
    result = defaultdict(list)
    for table in tables:
        _, exchange, pair = table.split(".", 2)
        result[exchange].append(pair)
    return dict(result)

def parse_performance_tables(tables: List[str]) -> Dict:
    """
    Parse performance table names into a structured format with strategies,
    experiments, and trials.
    """
    strategies = set()
    experiments_by_strategy = defaultdict(set)
    trials_by_experiment = defaultdict(list)

    for table in tables:
        _, strategy, experiment, trial = table.split(".", 3)
        strategies.add(strategy)
        experiments_by_strategy[strategy].add(experiment)
        trials_by_experiment[f"{strategy}.{experiment}"].append(trial)

    return {
        "strategies": list(strategies),
        "experiments_by_strategy": {
            strategy: list(experiments)
            for strategy, experiments in experiments_by_strategy.items()
        },
        "trials_by_experiment": dict(trials_by_experiment)
    } 