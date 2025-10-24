import logging

from deepalpharesearch.data_handlers.strategy_data_handler import StrategyDataHandler
from deepalpharesearch.exceptions import (
    StrategyLoadingError,
    StrategyValidationError,
    StrategyMetadataGenerationError,
    StrategyUploadingError,
    StrategyMetadataInsertionError,
)
from shared.logging.event_logger import EventLogger
from shared.logging.logs import LogKey
from shared.types.data import StrategyInsertionStatus


logger = logging.getLogger(__name__)


class StrategyInsertion:
    """Handles the insertion and validation of new trading strategies.

    This class manages the process of inserting a new strategy based on its raw code.
    It performs validation, metadata extraction, and stores the strategy in the
    appropriate data stores for later use in experiments and trials.

    Attributes
    ----------
        logger: The event logger for recording strategy insertion operations.
        raw_code: The raw Python code of the strategy to be inserted.
        status: The current status of the strategy insertion process.

    """

    def __init__(
        self,
        raw_code: str,
    ):
        """Initialize the strategy insertion.

        Args:
        ----
            raw_code: The raw code of the strategy.

        """
        self.logger = EventLogger(logger)
        self.raw_code = raw_code
        self.status = None

    def run(self):
        """Insert the strategy."""
        try:
            strategy_data_handler = StrategyDataHandler()
            strategy_data_handler.load_strategy_class(raw_code=self.raw_code)
            strategy_data_handler.validate()
            strategy_data_handler.generate_metadata()
            strategy_data_handler.upload()
            strategy_data_handler.insert_metadata()

            self.status = StrategyInsertionStatus.SUCCESS

            self.logger.log(
                LogKey.STRATEGY_INSERTION_COMPLETE,
                strategy_name=strategy_data_handler.name,
            )

        except StrategyLoadingError as e:
            self.status = StrategyInsertionStatus.FAILED
            self.logger.log(
                LogKey.STRATEGY_INSERTION_LOADING_ERROR,
                strategy_name=strategy_data_handler.name,
                error=e,
                exc=True,
            )
        except StrategyValidationError as e:
            self.status = StrategyInsertionStatus.FAILED
            self.logger.log(
                LogKey.STRATEGY_INSERTION_VALIDATION_ERROR,
                strategy_name=strategy_data_handler.name,
                error=e,
                exc=True,
            )
        except StrategyMetadataGenerationError as e:
            self.status = StrategyInsertionStatus.FAILED
            self.logger.log(
                LogKey.STRATEGY_INSERTION_METADATA_GENERATION_ERROR,
                strategy_name=strategy_data_handler.name,
                error=e,
                exc=True,
            )
        except StrategyUploadingError as e:
            self.status = StrategyInsertionStatus.FAILED
            self.logger.log(
                LogKey.STRATEGY_INSERTION_UPLOADING_ERROR,
                strategy_name=strategy_data_handler.name,
                error=e,
                exc=True,
            )
        except StrategyMetadataInsertionError as e:
            self.status = StrategyInsertionStatus.FAILED
            self.logger.log(
                LogKey.STRATEGY_INSERTION_METADATA_INSERTION_ERROR,
                strategy_name=strategy_data_handler.name,
                error=e,
                exc=True,
            )
        except Exception as e:
            self.status = StrategyInsertionStatus.FAILED
            self.logger.log(
                LogKey.STRATEGY_INSERTION_UNKNOWN_ERROR,
                strategy_name=strategy_data_handler.name,
                error=e,
                exc=True,
            )

        return self.status

    def _complete(self):
        """Complete the strategy insertion."""
        pass

    def _cleanup(self):
        """Cleanup resources in test mode."""
        pass

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        try:
            self._complete()
        finally:
            self._cleanup()
