"""Shared models for the DeepAlphaResearch API client.

These models mirror the database models but use BaseModel instead of DBModel
to remove SQLAlchemy dependencies.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class MasterMarketDataModel(BaseModel):
    """Model for master market data table."""

    id: str = Field(...)
    table_id: str = Field(...)
    exchange: str = Field(...)
    pair: str = Field(...)
    candle_interval: str = Field(...)
    since: str = Field(...)
    until: str = Field(...)
    market_data_type: str = Field(...)  # new, reused, extended
    status: str = Field(...)
    created_at: datetime = Field(...)
    rows_count_theoretical: Optional[int] = Field(None)
    is_consistent: Optional[bool] = Field(None)


class ExperimentsModel(BaseModel):
    """Model for the experiments table."""

    id: str = Field(...)
    strategy_name: str = Field(...)
    strategy_version: str = Field(...)
    num_trials: int = Field(...)
    created_at: datetime = Field(...)
    completed_at: Optional[datetime] = Field(None)
    status: str = Field(...)
    benchmark_market_data_id: str = Field(...)
    required_market_data_ids: str = Field(...)  # Store as JSON string
    config: str = Field(...)
    since: str = Field(...)
    until: str = Field(...)


class TrialsModel(BaseModel):
    """Model for the trials table."""

    id: str = Field(...)
    experiment_id: str = Field(...)
    status: str = Field(...)
    created_at: datetime = Field(...)
    completed_at: Optional[datetime] = Field(None)


class StrategiesModel(BaseModel):
    """Model for the strategies table."""

    id: str = Field(...)
    name: str = Field(...)
    version: str = Field(...)
    description: Optional[str] = Field(...)
    created_at: datetime = Field(...)
    parameters: str = Field(...)
    default_experiment_config: str = Field(...)


class AgentSessionsModel(BaseModel):
    """Model for the agent_sessions table."""

    id: str = Field(...)
    scenario: str = Field(...)
    status: str = Field(...)
    number_of_runs: int = Field(...)
    current_code: Optional[str] = Field(None)
    previous_codes: str = Field(
        ...
    )  # JSON string storing list of previous code versions
    previous_user_instructions: str = Field(
        ...
    )  # JSON string storing list of previous user instructions
    investment_committee_instructions: Optional[str] = Field(None)
    stack_trace: Optional[str] = Field(None)
    metrics: Optional[str] = Field(None)  # JSON string storing trial metrics
    trial_id: Optional[str] = Field(None)
    created_at: datetime = Field(...)
    updated_at: datetime = Field(...)
