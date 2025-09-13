from deepalpharesearch.data_handlers.strategy_data_handler import StrategyDataHandler
from deepalpharesearch.exceptions import (
    StrategyLoadingError,
    StrategyValidationError,
    StrategyMetadataGenerationError,
    StrategyUploadingError,
    StrategyMetadataInsertionError,
)
import logging


logger = logging.getLogger(__name__)


class StrategyInserter:
    """Strategy inserter.

    Inserts a new strategy based on its raw code.

    Attributes
    ----------
        raw_code: The raw code of the strategy.

    """

    def __init__(
        self,
        raw_code: str,
    ):
        """Initialize the strategy inserter.

        Args:
        ----
            raw_code: The raw code of the strategy.

        """
        self.raw_code = raw_code

    def run(self):
        """Insert the strategy."""
        try:
            strategy_data_handler = StrategyDataHandler()
            strategy_data_handler.load_strategy_class(raw_code=self.raw_code)
            strategy_data_handler.validate()
            strategy_data_handler.generate_metadata()
            strategy_data_handler.upload()
            strategy_data_handler.insert_metadata()

            logger.info(
                f"✓ Strategy '{strategy_data_handler.name}' inserted successfully"
            )

        except StrategyLoadingError as e:
            logger.exception(
                f"✗ Error while loading strategy '{strategy_data_handler.name}': {e}"
            )
        except StrategyValidationError as e:
            logger.exception(
                f"✗ Error while validating strategy '{strategy_data_handler.name}': {e}"
            )
        except StrategyMetadataGenerationError as e:
            logger.exception(
                "✗ Error while generating metadata "
                f"for strategy '{strategy_data_handler.name}': {e}"
            )
        except StrategyUploadingError as e:
            logger.exception(
                f"✗ Error while uploading strategy '{strategy_data_handler.name}': {e}"
            )
        except StrategyMetadataInsertionError as e:
            logger.exception(
                "✗ Error while inserting metadata for strategy "
                f"'{strategy_data_handler.name}': {e}"
            )
        except Exception as e:
            logger.exception(
                f"✗ Unknown error while inserting strategy "
                f"'{strategy_data_handler.name}': {e}"
            )
