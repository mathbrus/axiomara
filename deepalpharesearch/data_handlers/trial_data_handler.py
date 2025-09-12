import logging
import time

from deepalpharesearch.trading.performance import Performance
from deepalpharesearch.utils import int_timestamp_to_datetime
from shared.postgres.db_utils import (
    table_factory,
    get_database_engine,
    get_database_metadata,
)
from shared.postgres.operations import (
    insert_into_table,
    update_table,
)
from shared.postgres.table_types import TableType
from shared.types.data import TrialStatus

logger = logging.getLogger(__name__)


class TrialDataHandler:
    """Handler for managing interactions with trial data.

    This class provides methods for storing and retrieving trial-related
    data, including trial metadata, performance metrics, and orderbook
    history. It manages database interactions for trial tracking and
    results storage.

    Attributes
    ----------
        engine: Database engine for data persistence.
        metadata: Database metadata for data persistence.
        trial_id: Unique identifier for the trial.
        experiment_id: Identifier of the parent experiment.

    """

    def __init__(self, trial_id: str, experiment_id: str):
        """Initialize the trial data handler."""
        self.engine = get_database_engine()
        self.metadata = get_database_metadata()
        self.trial_id = trial_id
        self.experiment_id = experiment_id

    def insert_trial(self) -> None:
        """Insert a new trial entry with 'running' status.

        Note:
        ----
            The trial is created with a 'running' status and the current
            timestamp as its creation time. The completion time is set to None
            until the trial is finished.

        """
        insert_into_table(
            table_type=TableType.TRIALS,
            values={
                "id": self.trial_id,
                "experiment_id": self.experiment_id,
                "status": TrialStatus.RUNNING.value,
                "created_at": int_timestamp_to_datetime(
                    int(time.time() * 1000)
                ),  # time.time() returns seconds
                "completed_at": None,
            },
            engine=self.engine,
            metadata=self.metadata,
        )

    def complete_trial(self, status: TrialStatus) -> None:
        """Complete a trial with corresponding status.

        Note:
        ----
            This method updates the trial's status and sets
            its completion time to the current timestamp.

        """
        # Create table object for SQLAlchemy expression
        table = table_factory(metadata=self.metadata, type=TableType.TRIALS)

        update_table(
            table_type=TableType.TRIALS,
            values={
                "status": status.value,
                "completed_at": int_timestamp_to_datetime(
                    int(time.time() * 1000)
                ),  # time.time() returns seconds
            },
            where_condition=table.c.id == self.trial_id,
            engine=self.engine,
            metadata=self.metadata,
        )

    def persist_performance_data(self, performance: Performance) -> None:
        """Save the trial performance data to the database.

        Args:
        ----
            performance: Performance object containing the trial results.

        Note:
        ----
            The performance data is converted to a DataFrame before being
            stored in the database.

        """
        insert_into_table(
            table_type=TableType.TRIAL_PERFORMANCE,
            values=performance.to_dataframe(),
            engine=self.engine,
            metadata=self.metadata,
            **{"trial_id": self.trial_id},
        )
