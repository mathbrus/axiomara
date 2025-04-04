import logging

from deepalpharesearch.data.db.db import Database
from deepalpharesearch.trading.performance import Performance


logger = logging.getLogger(__name__)

class ExperimentDataHandler:
    def __init__(self, db: bool = False):
        if db:
            self.database = Database(logger)

    def persist_performance_data(
        self, 
        experiment_id: str, 
        trial_id: str, 
        performance: Performance
    ) -> None:
        """
        Save the experiment data to the database.
        """
        # TODO : Implement this method to save the experiment data to the database
        pass
