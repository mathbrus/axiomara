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
