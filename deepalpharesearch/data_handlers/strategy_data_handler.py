import inspect
import tempfile

from deepalpharesearch.exceptions import StrategyLoadingError, StrategyUploadingError
from deepalpharesearch.strategy.strategy import Strategy, BaseStrategyParameters
from shared.minio.operations import upload_file


class StrategyDataHandler:
    """Handler for managing interactions with strategy data."""

    def __init__(
        self,
        raw_code: str,
    ):
        """Initialize the strategy data handler.
        This handler works using the raw code of the strategy.

        Args:
        ----
            raw_code: The raw code of the strategy

        Attributes:
        ----------
            raw_code: The raw code of the strategy
            strategy_class: The strategy class
            metadata: The strategy metadata

        """
        self.raw_code = raw_code
        self.strategy_class = None
        self.metadata = None

    def load(self) -> Strategy:
        """Load the strategy class."""
        # Create a new isolated namespace
        local_ns = {}

        try:
            # Execute the code safely inside the namespace
            exec(self.raw_code, {}, local_ns)
        except Exception as e:
            raise StrategyLoadingError(f"Error loading strategy: {e}")

        # Find the strategy class
        for obj in local_ns.values():
            if (
                inspect.isclass(obj)
                and issubclass(obj, Strategy)
                and obj is not Strategy
            ):
                self.strategy_class = obj
            if (
                inspect.isclass(obj)
                and issubclass(obj, BaseStrategyParameters)
                and obj is not BaseStrategyParameters
            ):
                strategy_parameters_class = obj

        if self.strategy_class is None:
            raise StrategyLoadingError("No valid subclass of Strategy found in code.")
        if not strategy_parameters_class:
            raise StrategyLoadingError(
                "No valid subclass of BaseStrategyParameters found in code."
            )

    def validate(self) -> None:
        """Validate a strategy."""
        pass

    def generate_metadata(self) -> None:
        """Generate the strategy metadata."""
        # Extract parameter information
        strategy_parameters = []
        for (
            field_name,
            field_info,
        ) in self.strategy_class.parameters_model.model_fields.items():
            default_value = field_info.default

            param = {
                "name": field_name,
                "param_type": str(field_info.annotation),
                "description": field_info.description or "",
                "default_value": default_value,
                "required": field_info.is_required(),
            }
            strategy_parameters.append(param)

        metadata = {
            "strategy_name": self.strategy_class.__name__,
            "parameters": strategy_parameters,
        }

        self.metadata = metadata

    def upload(self) -> None:
        """Upload the strategy as Python code to MinIO."""
        try:
            # Create a temporary file that will be automatically cleaned up
            with tempfile.NamedTemporaryFile(
                mode="w", suffix=".py", delete=True
            ) as temp_file:
                temp_file.write(self.raw_code)
                temp_file.flush()  # Ensure data is written to disk
                # Upload the file
                upload_file(
                    temp_file.name,
                    f"strategies/{self.strategy_class.__name__}/implementation.py",
                )
        except Exception as e:
            raise StrategyUploadingError(f"Error uploading strategy: {e}")

    def insert_metadata(self) -> None:
        """Insert the strategy metadata."""
        pass
