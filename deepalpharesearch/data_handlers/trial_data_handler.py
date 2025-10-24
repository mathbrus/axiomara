import logging
import time
import os

from deepalpharesearch.trading.performance import Performance
from deepalpharesearch.utils import int_timestamp_to_datetime
from shared.logging.config import (
    LOCAL_TRIAL_LOGS_FILE_PATH,
    OBJECT_STORE_TRIAL_LOGS_FILE_PATH,
    LOCAL_TRIAL_TRACEBACK_FILE_PATH,
    OBJECT_STORE_TRIAL_TRACEBACK_FILE_PATH,
)
from shared.minio.operations import upload_file
from shared.postgres.operations import (
    insert_into_table,
    update_table,
)
from shared.postgres.table_types import TableType
from shared.postgres.utils import (
    get_database_engine,
    get_database_metadata,
)
from shared.types.data import TrialStatus

logger = logging.getLogger(__name__)


class TrialDataHandler:
    """Handles all interactions with trial data storage and retrieval.

    This class provides methods for storing and retrieving trial-related
    data, including trial metadata and performance metrics. It manages
    database interactions for trial tracking and results storage,
    providing a unified interface for trial data operations.

    Attributes
    ----------
        engine: Database engine for data persistence.
        metadata: Database metadata for data persistence.
        trial_id: Unique identifier for the trial.
        experiment_id: Identifier of the parent experiment.

    """

    def __init__(self, trial_id: str, experiment_id: str):
        """Initialize the trial data handler.

        Args:
        ----
            trial_id: Unique identifier for the trial.
            experiment_id: Identifier of the parent experiment.

        """
        self.engine = get_database_engine()
        self.metadata = get_database_metadata()
        self.trial_id = trial_id
        self.experiment_id = experiment_id

    def insert_trial(self) -> None:
        """Inserts a new trial entry in the database with 'running' status.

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
        """Completes a trial in the database with corresponding status.

        Note:
        ----
            This method updates the trial's status and sets
            its completion time to the current timestamp.

        """
        update_table(
            table_type=TableType.TRIALS,
            filters={"id": self.trial_id},
            values={
                "status": status.value,
                "completed_at": int_timestamp_to_datetime(
                    int(time.time() * 1000)
                ),  # time.time() returns seconds
            },
            engine=self.engine,
            metadata=self.metadata,
        )

    def persist_performance_data(self, performance: Performance) -> None:
        """Saves the trial performance data to the database.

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

    def persist_trial_logs(self) -> None:
        """Persists the trial logs file to the object store."""
        upload_file(
            local_path=LOCAL_TRIAL_LOGS_FILE_PATH.format(trial_id=self.trial_id),
            destination_path=OBJECT_STORE_TRIAL_LOGS_FILE_PATH.format(
                trial_id=self.trial_id
            ),
        )

    def persist_trial_traceback(self) -> None:
        """Persists the trial traceback file to the object store."""
        upload_file(
            local_path=LOCAL_TRIAL_TRACEBACK_FILE_PATH.format(trial_id=self.trial_id),
            destination_path=OBJECT_STORE_TRIAL_TRACEBACK_FILE_PATH.format(
                trial_id=self.trial_id
            ),
        )

    def cleanup_local_logs(self) -> None:
        """Cleans up the local logs files."""
        os.remove(LOCAL_TRIAL_LOGS_FILE_PATH.format(trial_id=self.trial_id))
        os.remove(LOCAL_TRIAL_TRACEBACK_FILE_PATH.format(trial_id=self.trial_id))
