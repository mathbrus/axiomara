import json
import logging
import time
from typing import List

from deepalpharesearch.trading.performance import BenchmarkPerformance
from deepalpharesearch.utils import int_timestamp_to_datetime
from shared.postgres.operations import (
    insert_into_table,
    update_table,
)
from shared.postgres.table_types import TableType
from shared.postgres.utils import (
    get_database_engine,
    get_database_metadata,
)
from shared.types.data import ExperimentStatus

logger = logging.getLogger(__name__)


class ExperimentDataHandler:
    """Handles all interactions with experiment data storage and retrieval.

    This class provides methods for storing and retrieving experiment-level
    data. It manages database interactions for experiment tracking and
    metadata storage, providing a unified interface for experiment data
    operations.

    Attributes
    ----------
        engine: Database engine for data persistence.
        metadata: Database metadata for data persistence.
        experiment_id: Unique identifier for the experiment.
        strategy_name: Name of the strategy.
        num_trials: Number of trials.
        benchmark_market_data_id: Id of the benchmark market data.
        required_market_data_ids: List of market data ids.
        since: Start time in ISO8601 format.
        until: End time in ISO8601 format.

    """

    def __init__(
        self,
        experiment_id: str,
        experiment_config: dict,
        benchmark_market_data_id: str,
        required_market_data_ids: List[str],
    ):
        """Initialize the experiment data handler.

        Args:
        ----
            experiment_id: Unique identifier for the experiment.
            experiment_config: Configuration for the experiment.
            benchmark_market_data_id: Id of the benchmark market data.
            required_market_data_ids: List of market data ids.

        """
        self.engine = get_database_engine()
        self.metadata = get_database_metadata()
        self.experiment_id = experiment_id
        self.experiment_config = experiment_config
        self.strategy_name = experiment_config["strategy_name"]
        self.strategy_version = experiment_config["strategy_version"]
        self.num_trials = experiment_config["number_of_trials"]
        self.benchmark_market_data_id = benchmark_market_data_id
        self.required_market_data_ids = required_market_data_ids
        self.since = experiment_config["since"]
        self.until = experiment_config["until"]

    def insert_experiment(self) -> None:
        """Insert a new experiment entry with 'running' status.

        Note:
        ----
            The experiment is created with the current timestamp as its
            creation time.

        """
        required_market_data_ids_as_json = json.dumps(self.required_market_data_ids)
        config_as_json = json.dumps(self.experiment_config)
        insert_into_table(
            table_type=TableType.EXPERIMENTS,
            values={
                "id": self.experiment_id,
                "strategy_name": self.strategy_name,
                "strategy_version": self.strategy_version,
                "num_trials": self.num_trials,
                "created_at": int_timestamp_to_datetime(int(time.time() * 1000)),
                "completed_at": None,
                "status": ExperimentStatus.RUNNING.value,
                "benchmark_market_data_id": self.benchmark_market_data_id,
                "required_market_data_ids": required_market_data_ids_as_json,
                "config": config_as_json,
                "since": self.since,
                "until": self.until,
            },
            engine=self.engine,
            metadata=self.metadata,
        )

    def persist_benchmark_performance_data(
        self, performance: BenchmarkPerformance
    ) -> None:
        """Persist the benchmark performance data to the database."""
        insert_into_table(
            table_type=TableType.BENCHMARK_PERFORMANCE,
            values=performance.to_dataframe(),
            engine=self.engine,
            metadata=self.metadata,
            **{"experiment_id": self.experiment_id},
        )

    def complete_experiment(self, status: ExperimentStatus) -> None:
        """Complete an experiment with corresponding status."""
        update_table(
            table_type=TableType.EXPERIMENTS,
            filters={"id": self.experiment_id},
            values={
                "status": status.value,
                "completed_at": int_timestamp_to_datetime(int(time.time() * 1000)),
            },
            engine=self.engine,
            metadata=self.metadata,
        )
