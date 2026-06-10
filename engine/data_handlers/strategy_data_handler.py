import ast
import inspect
import json
import os
import tempfile
from datetime import datetime

from minio.error import S3Error

from engine.exceptions import (
    StrategyLoadingError,
    StrategyMetadataGenerationError,
    StrategyMetadataInsertionError,
    StrategyUploadingError,
)
from engine.strategy.strategy import BaseStrategy, BaseStrategyParameters
from engine.utils import generate_random_id
from shared.minio.operations import upload_file
from shared.minio.utils import read_strategy_from_object_store_as_text
from shared.postgres.operations import insert_into_table
from shared.postgres.table_types import TableType
from shared.postgres.utils import get_database_engine, get_database_metadata

OBJECT_STORE_STRATEGIES_DIR = os.environ["OBJECT_STORE_STRATEGIES_DIR"]

# Base defaults for default_experiment_config (temporary solution)
DEFAULT_EXPERIMENT_CONFIG_BASE = {
    "number_of_trials": 1,
    "strategy_name": "",
    "strategy_version": "",
    "strategy_parameters": {},
    "trading_eac": [["binance", "BTC"]],
    "benchmark_eac": ["binance", "BTC"],
    "since": "2024-01-01T00:00:00Z",
    "until": "2024-01-01T00:20:00Z",
    "candle_interval": "1m",
    "portfolio_currency": "USDT",
    "initial_investment": {"binance": 100000.0},
    "backtesting_cycle_window": 120000,
    "max_backtesting_cycles": 50,
}


def _default_value_from_str(s: str):
    """Parse default_value from Pydantic field into a JSON value."""
    if s is None or s == "None" or s == "null":
        return None
    if s == "True":
        return True
    if s == "False":
        return False
    try:
        return int(s)
    except (ValueError, TypeError):
        pass
    try:
        return float(s)
    except (ValueError, TypeError):
        pass
    try:
        return ast.literal_eval(s)
    except (ValueError, SyntaxError, TypeError):
        pass
    return s


def _build_strategy_parameters_from_param_list(param_list: list) -> dict:
    """Build strategy_parameters dict from param list."""
    result = {}
    for param in param_list:
        name = param.get("name") or param.get("parameter_name") or ""
        if not name:
            continue
        raw = param.get("default_value") or param.get("default")
        if raw is None:
            continue
        s = str(raw)
        val = _default_value_from_str(s)
        result[name] = [val]
    return result


class StrategyDataHandler:
    """Handles all interactions with strategy data storage and retrieval.

    This class provides methods for loading, storing, and managing strategy data
    including strategy classes, metadata, and code. It interfaces with both the
    database and object storage systems to provide a unified interface for
    strategy data operations.

    Attributes
    ----------
        raw_code: The raw Python code of the strategy.
        strategy_class: The loaded strategy class object.
        name: The name of the strategy.
        version: The version of the strategy.
        strategy_metadata: The extracted metadata from the strategy.
        engine: The database engine for data operations.
        db_metadata: The database metadata for table operations.

    """

    def __init__(
        self,
    ):
        """Initialize the strategy data handler.

        Attributes
        ----------
            raw_code: The raw code of the strategy
            strategy_class: The strategy class
            name: The name of the strategy
            version: The version of the strategy
            strategy_metadata: The strategy metadata
            engine: The database engine
            db_metadata: The database metadata

        """
        self.raw_code = None
        self.strategy_class = None
        self.name = None
        self.version = None
        self.strategy_metadata = None

        self.engine = get_database_engine()
        self.db_metadata = get_database_metadata()

    def load_strategy_class(
        self,
        raw_code: str = None,
        name: str = None,
        version: str = None,
    ) -> BaseStrategy:
        """Load the strategy class.

        Args:
        ----
            raw_code: The raw code of the strategy
            name: The name of a strategy present in the object store
            version: The version of the strategy

        """
        if raw_code is None and name is None:
            raise StrategyLoadingError(
                "Either raw_code or strategy_name + version must be provided"
            )
        if (raw_code is not None and name is not None) or (
            name is not None and version is None
        ):
            raise StrategyLoadingError(
                "Only one of raw_code or (strategy_name + version) must be provided"
            )

        try:
            self.raw_code = (
                raw_code
                if raw_code is not None
                else read_strategy_from_object_store_as_text(name, version)
            )

            namespace = {
                "__name__": "user_code",
                "__builtins__": __builtins__,
            }

            exec(self.raw_code, namespace, namespace)

            # Find the strategy class
            for obj in namespace.values():
                if (
                    inspect.isclass(obj)
                    and issubclass(obj, BaseStrategy)
                    and obj is not BaseStrategy
                ):
                    self.strategy_class = obj
                if (
                    inspect.isclass(obj)
                    and issubclass(obj, BaseStrategyParameters)
                    and obj is not BaseStrategyParameters
                ):
                    strategy_parameters_class = obj

            if self.strategy_class is None or not strategy_parameters_class:
                raise StrategyLoadingError(
                    "Missing valid subclass of Strategy or BaseStrategyParameters."
                )

            self.name = self.strategy_class.__name__
            self.version = self.strategy_class.version

            return self.strategy_class
        except S3Error as e:
            if e.code == "NoSuchKey":
                message = (
                    f"Strategy not found in object store: {name} version: {version}"
                )
                raise StrategyLoadingError(message)
            raise StrategyLoadingError(f"Object store error loading strategy: {e}")
        except Exception as e:
            raise StrategyLoadingError(f"Error loading strategy: {e}")

    def validate(self) -> None:
        """Validate a strategy."""
        pass

    def generate_metadata(self) -> None:
        """Generate the strategy metadata."""
        try:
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
                    "default_value": str(default_value),
                    "required": field_info.is_required(),
                }
                strategy_parameters.append(param)

            default_config = dict(DEFAULT_EXPERIMENT_CONFIG_BASE)
            default_config["strategy_name"] = self.name
            default_config["strategy_version"] = self.version
            default_config["number_of_trials"] = 1
            default_config["strategy_parameters"] = (
                _build_strategy_parameters_from_param_list(strategy_parameters)
            )

            metadata = {
                "id": generate_random_id(),
                "name": self.name,
                "description": self.strategy_class.description,
                "version": self.version,
                "created_at": datetime.now(),
                "parameters": json.dumps(strategy_parameters),
                "default_experiment_config": json.dumps(default_config),
            }

            self.strategy_metadata = metadata
        except Exception as e:
            raise StrategyMetadataGenerationError(
                f"Error generating strategy metadata: {e}"
            )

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
                    f"{OBJECT_STORE_STRATEGIES_DIR}"
                    f"/{self.name}"
                    f"/{self.version}"
                    f"/implementation.py",
                )
        except Exception as e:
            raise StrategyUploadingError(f"Error uploading strategy: {e}")

    def insert_metadata(self) -> None:
        """Insert the strategy metadata."""
        try:
            insert_into_table(
                table_type=TableType.STRATEGIES,
                values=self.strategy_metadata,
                engine=self.engine,
                metadata=self.db_metadata,
            )
        except Exception as e:
            raise StrategyMetadataInsertionError(
                f"Error inserting strategy metadata: {e}"
            )
