from pydantic import Field
from typing import Union
from datetime import datetime
from sqlalchemy import BigInteger, Numeric
from shared.pydantic_models import DBModel, SQLAlchemyConfig
from shared.table_types import TableType

# Define OHLCV model with SQLAlchemy configuration
class OHLCVModel(DBModel):
    __table_type__ = TableType.OHLCV
    
    timestamp: datetime = Field(..., sa=SQLAlchemyConfig(primary_key=True))
    open: float = Field(...)
    high: float = Field(...)
    low: float = Field(...)
    close: float = Field(...)
    volume: float = Field(...)

    @classmethod
    def get_table_name(cls, exchange: str, pair: str) -> str:
        """Generate OHLCV table name using exchange and pair"""
        
        if not exchange or not pair:
            raise ValueError("Exchange and pair are required for OHLCV table names")
            
        return f"{cls.__table_type__.value}.{exchange}.{pair}"

# Define Performance model with SQLAlchemy configuration
class PerformanceModel(DBModel):
    __table_type__ = TableType.PERFORMANCE
    
    timestamp: datetime = Field(..., sa=SQLAlchemyConfig(primary_key=True))
    roi: float = Field(...)
    net_profit: float = Field(...)
    portfolio_value: float = Field(...)

    @classmethod
    def get_table_name(cls, trial_id: str) -> str:
        """Generate Performance table name using trial_id"""
        
        if not trial_id:
            raise ValueError("Trial ID is required for Performance table names")
            
        return f"{cls.__table_type__.value}.{trial_id}"

# Define Experiments model with SQLAlchemy configuration
class ExperimentsModel(DBModel):
    __table_type__ = TableType.EXPERIMENTS
    
    id: str = Field(..., sa=SQLAlchemyConfig(primary_key=True))
    strategy_name: str = Field(...)
    num_trials: int = Field(...)
    created_at: datetime = Field(...)

    @classmethod
    def get_table_name(cls) -> str:
        """Generate Experiments table name"""
        return f"{cls.__table_type__.value}"

# Define OrderbookHistory model with SQLAlchemy configuration
class OrderbookHistoryModel(DBModel):
    __table_type__ = TableType.ORDERBOOK_HISTORY
    
    termination_ts: datetime = Field(...)
    exchange: str = Field(...)
    pair: str = Field(...)
    direction: str = Field(...)  # 'long' or 'short'
    order_price: float = Field(...)
    filled_price: float = Field(None, sa=SQLAlchemyConfig(nullable=True))
    qty: float = Field(...)
    order_id: str = Field(..., sa=SQLAlchemyConfig(index=True))

    @classmethod
    def get_table_name(cls, trial_id: str) -> str:
        """Generate OrderbookHistory table name using trial_id"""
        
        if not trial_id:
            raise ValueError("Trial ID is required for OrderbookHistory table names")
            
        return f"{cls.__table_type__.value}.{trial_id}"

class TrialsModel(DBModel):
    __table_type__ = TableType.TRIALS
    
    id: str = Field(..., sa=SQLAlchemyConfig(primary_key=True))
    experiment_id: str = Field(..., sa=SQLAlchemyConfig(index=True))
    status: str = Field(...)  # 'running' or 'success'
    created_at: datetime = Field(...)
    completed_at: Union[datetime, None] = Field(None, sa=SQLAlchemyConfig(nullable=True))

    @classmethod
    def get_table_name(cls) -> str:
        """Generate Trials table name"""
        return f"{cls.__table_type__.value}"
