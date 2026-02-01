from pydantic import Field
from typing import Union
from datetime import datetime

from shared.postgres.pydantic_models import DBModel, SQLAlchemyConfig
from shared.postgres.table_types import TableType


class MasterMarketDataModel(DBModel):
    """Model for master market data table."""

    __table_type__ = TableType.MASTER_MARKET_DATA

    id: str = Field(..., json_schema_extra={"sa": SQLAlchemyConfig(primary_key=True)})
    table_id: str = Field(...)
    exchange: str = Field(...)
    pair: str = Field(...)
    candle_interval: str = Field(...)
    since: str = Field(...)
    until: str = Field(...)
    market_data_type: str = Field(...)  # new, reused, extended
    status: str = Field(...)
    created_at: datetime = Field(...)
    rows_count_theoretical: Union[int, None] = Field(
        None, json_schema_extra={"sa": SQLAlchemyConfig(nullable=True)}
    )
    is_consistent: Union[bool, None] = Field(
        None, json_schema_extra={"sa": SQLAlchemyConfig(nullable=True)}
    )

    @classmethod
    def get_table_name(cls) -> str:
        """Generate MasterMarketData table name.

        Returns
        -------
            The table name for master market data.

        """
        return f"{cls.__table_type__.value}"


class ExperimentsModel(DBModel):
    """Model for the experiments table."""

    __table_type__ = TableType.EXPERIMENTS

    id: str = Field(..., json_schema_extra={"sa": SQLAlchemyConfig(primary_key=True)})
    strategy_name: str = Field(...)
    strategy_version: str = Field(...)
    num_trials: int = Field(...)
    created_at: datetime = Field(...)
    completed_at: Union[datetime, None] = Field(
        None, json_schema_extra={"sa": SQLAlchemyConfig(nullable=True)}
    )
    status: str = Field(...)
    benchmark_market_data_id: str = Field(...)
    required_market_data_ids: str = Field(...)  # Store as JSON string
    config: str = Field(
        ..., json_schema_extra={"sa": SQLAlchemyConfig(nullable=False)}
    )  # Full experiment creation payload as JSON
    since: str = Field(...)
    until: str = Field(...)

    @classmethod
    def get_table_name(cls) -> str:
        """Generate Experiments table name.

        Returns
        -------
            The table name for experiments.

        """
        return f"{cls.__table_type__.value}"


class TrialsModel(DBModel):
    """Model for the trials table."""

    __table_type__ = TableType.TRIALS

    id: str = Field(..., json_schema_extra={"sa": SQLAlchemyConfig(primary_key=True)})
    experiment_id: str = Field(
        ..., json_schema_extra={"sa": SQLAlchemyConfig(index=True)}
    )
    status: str = Field(...)
    created_at: datetime = Field(...)
    completed_at: Union[datetime, None] = Field(
        None, json_schema_extra={"sa": SQLAlchemyConfig(nullable=True)}
    )

    @classmethod
    def get_table_name(cls) -> str:
        """Generate Trials table name.

        Returns
        -------
            The table name for trials.

        """
        return f"{cls.__table_type__.value}"


class AgentSessionsModel(DBModel):
    """Model for the agent_sessions table."""

    __table_type__ = TableType.AGENT_SESSIONS

    id: str = Field(..., json_schema_extra={"sa": SQLAlchemyConfig(primary_key=True)})
    scenario: str = Field(
        ..., json_schema_extra={"sa": SQLAlchemyConfig(nullable=False)}
    )
    status: str = Field(...)
    number_of_runs: int = Field(...)
    current_code: Union[str, None] = Field(
        None, json_schema_extra={"sa": SQLAlchemyConfig(nullable=True)}
    )
    previous_codes: str = Field(
        ...
    )  # JSON string storing list of previous code versions
    previous_user_instructions: str = Field(
        ...
    )  # JSON string storing list of previous user instructions
    investment_committee_instructions: Union[str, None] = Field(
        None, json_schema_extra={"sa": SQLAlchemyConfig(nullable=True)}
    )
    stack_trace: Union[str, None] = Field(
        None, json_schema_extra={"sa": SQLAlchemyConfig(nullable=True)}
    )
    metrics: Union[str, None] = Field(
        None, json_schema_extra={"sa": SQLAlchemyConfig(nullable=True)}
    )  # JSON string storing trial metrics
    trial_id: Union[str, None] = Field(
        None, json_schema_extra={"sa": SQLAlchemyConfig(nullable=True)}
    )
    created_at: datetime = Field(...)
    updated_at: datetime = Field(...)

    @classmethod
    def get_table_name(cls) -> str:
        """Generate AgentSessions table name.

        Returns
        -------
            The table name for agent sessions.

        """
        return f"{cls.__table_type__.value}"


class StrategiesModel(DBModel):
    """Model for the strategies table."""

    __table_type__ = TableType.STRATEGIES

    id: str = Field(..., json_schema_extra={"sa": SQLAlchemyConfig(primary_key=True)})
    name: str = Field(...)
    version: str = Field(...)
    description: str = Field(
        ..., json_schema_extra={"sa": SQLAlchemyConfig(nullable=True)}
    )
    created_at: datetime = Field(...)
    parameters: str = Field(...)
    default_experiment_config: str = Field(
        ..., json_schema_extra={"sa": SQLAlchemyConfig(nullable=False)}
    )  # Default experiment creation payload as JSON

    @classmethod
    def get_table_name(cls) -> str:
        """Generate Strategies table name.

        Returns
        -------
            The table name for strategies.

        """
        return f"{cls.__table_type__.value}"


class MarketDataModel(DBModel):
    """Model for market data table."""

    __table_type__ = TableType.MARKET_DATA

    timestamp: datetime = Field(
        ..., json_schema_extra={"sa": SQLAlchemyConfig(primary_key=True)}
    )
    open: float = Field(...)
    high: float = Field(...)
    low: float = Field(...)
    close: float = Field(...)
    volume: float = Field(...)

    @classmethod
    def get_table_name(cls, id: str) -> str:
        """Generate table name using its unique identifier.

        Args:
        ----
            id: The unique identifier of the market data object.

        Returns:
        -------
            The generated table name in the format 'market_data.{id}'.

        Raises:
        ------
            ValueError: If either exchange or pair is empty or None.

        """
        if not id:
            raise ValueError("ID is required for market data table names")

        return f"{cls.__table_type__.value}.{id}"


class BenchmarkPerformanceModel(DBModel):
    """Model for benchmark performance tables."""

    __table_type__ = TableType.BENCHMARK_PERFORMANCE

    timestamp: datetime = Field(
        ..., json_schema_extra={"sa": SQLAlchemyConfig(primary_key=True)}
    )
    portfolio_value: float = Field(...)
    roi: float = Field(...)
    net_profit: float = Field(...)

    @classmethod
    def get_table_name(cls, experiment_id: str) -> str:
        """Generate experiment performance table name using experiment_id.

        Args:
        ----
            experiment_id: The unique identifier for the experiment.

        Returns:
        -------
            The generated table name in the format
                'benchmark_performance.{experiment_id}'.

        Raises:
        ------
            ValueError: If experiment_id is empty or None.

        """
        if not experiment_id:
            raise ValueError(
                "Experiment ID is required for benchmark performance table names"
            )

        return f"{cls.__table_type__.value}.{experiment_id}"
