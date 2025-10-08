import logging

from deepalpharesearch.data_handlers.strategy_data_handler import StrategyDataHandler
from deepalpharesearch.exceptions import (
    StrategyLoadingError,
    StrategyValidationError,
    StrategyMetadataGenerationError,
    StrategyUploadingError,
    StrategyMetadataInsertionError,
)
from shared.types.data import StrategyInsertionStatus


logger = logging.getLogger(__name__)


class StrategyInsertion:
    """Strategy insertion.

    Inserts a new strategy based on its raw code.

    Attributes
    ----------
        raw_code: The raw code of the strategy.
        status: Status of the strategy insertion.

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

            logger.info(
                f"✓ Strategy '{strategy_data_handler.name}' inserted successfully"
            )

        except StrategyLoadingError as e:
            self.status = StrategyInsertionStatus.FAILED
            logger.exception(
                f"✗ Error while loading strategy '{strategy_data_handler.name}': {e}"
            )
        except StrategyValidationError as e:
            self.status = StrategyInsertionStatus.FAILED
            logger.exception(
                f"✗ Error while validating strategy '{strategy_data_handler.name}': {e}"
            )
        except StrategyMetadataGenerationError as e:
            self.status = StrategyInsertionStatus.FAILED
            logger.exception(
                "✗ Error while generating metadata "
                f"for strategy '{strategy_data_handler.name}': {e}"
            )
        except StrategyUploadingError as e:
            self.status = StrategyInsertionStatus.FAILED
            logger.exception(
                f"✗ Error while uploading strategy '{strategy_data_handler.name}': {e}"
            )
        except StrategyMetadataInsertionError as e:
            self.status = StrategyInsertionStatus.FAILED
            logger.exception(
                "✗ Error while inserting metadata for strategy "
                f"'{strategy_data_handler.name}': {e}"
            )
        except Exception as e:
            self.status = StrategyInsertionStatus.FAILED
            logger.exception(
                f"✗ Unknown error while inserting strategy "
                f"'{strategy_data_handler.name}': {e}"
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
