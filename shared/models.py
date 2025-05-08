from pydantic import Field
from typing import Dict, Any, Union
from shared.pydantic_models import DBModel, SQLAlchemyConfig
from shared.table_types import TableType

# Define OHLCV model with SQLAlchemy configuration
class OHLCVModel(DBModel):
    __table_type__ = TableType.OHLCV
    
    timestamp: int = Field(..., sa=SQLAlchemyConfig(primary_key=True))
    open: float = Field(...)
    high: float = Field(...)
    low: float = Field(...)
    close: float = Field(...)
    volume: float = Field(...)

    @classmethod
    def get_table_name(cls, details_dict: Dict[str, Any]) -> str:
        """Generate OHLCV table name using exchange and pair"""
        exchange = details_dict.get('exchange')
        pair = details_dict.get('pair')
        
        if not exchange or not pair:
            raise ValueError("Exchange and pair are required for OHLCV table names")
            
        return f"{cls.__table_type__.value}.{exchange}.{pair}"

# Define Performance model with SQLAlchemy configuration
class PerformanceModel(DBModel):
    __table_type__ = TableType.PERFORMANCE
    
    timestamp: int = Field(..., sa=SQLAlchemyConfig(primary_key=True))
    roi: float = Field(...)
    net_profit: float = Field(...)
    portfolio_value: float = Field(...)

    @classmethod
    def get_table_name(cls, details_dict: Dict[str, Any]) -> str:
        """Generate Performance table name using trial_id"""
        trial_id = details_dict.get('trial_id')
        
        if not trial_id:
            raise ValueError("Trial ID is required for Performance table names")
            
        return f"{cls.__table_type__.value}.{trial_id}"

# Define Experiments model with SQLAlchemy configuration
class ExperimentsModel(DBModel):
    __table_type__ = TableType.EXPERIMENTS
    
    id: str = Field(..., sa=SQLAlchemyConfig(primary_key=True))
    strategy_name: str = Field(..., sa=SQLAlchemyConfig(index=True))
    num_trials: int = Field(...)
    created_at: int = Field(..., sa=SQLAlchemyConfig(index=True))

    @classmethod
    def get_table_name(cls, details_dict: Dict[str, Any]) -> str:
        """Generate Experiments table name"""
        return f"{cls.__table_type__.value}"

# Define OrderbookHistory model with SQLAlchemy configuration
class OrderbookHistoryModel(DBModel):
    __table_type__ = TableType.ORDERBOOK_HISTORY
    
    timestamp: int = Field(..., sa=SQLAlchemyConfig(primary_key=True))
    exchange: str = Field(..., sa=SQLAlchemyConfig(index=True))
    pair: str = Field(..., sa=SQLAlchemyConfig(index=True))
    direction: str = Field(..., sa=SQLAlchemyConfig(index=True))  # 'long' or 'short'
    order_price: float = Field(...)
    filled_price: float = Field(...)
    amount: float = Field(...)
    order_id: str = Field(..., sa=SQLAlchemyConfig(index=True))

    @classmethod
    def get_table_name(cls, details_dict: Dict[str, Any]) -> str:
        """Generate OrderbookHistory table name using trial_id"""
        trial_id = details_dict.get('trial_id')
        
        if not trial_id:
            raise ValueError("Trial ID is required for OrderbookHistory table names")
            
        return f"orderbook.{trial_id}"

class TrialsModel(DBModel):
    __table_type__ = TableType.TRIALS
    
    id: str = Field(..., sa=SQLAlchemyConfig(primary_key=True))
    experiment_id: str = Field(..., sa=SQLAlchemyConfig(index=True))
    status: str = Field(..., sa=SQLAlchemyConfig(index=True))  # 'running' or 'success'
    created_at: int = Field(..., sa=SQLAlchemyConfig(index=True))
    completed_at: Union[int, None] = Field(None, sa=SQLAlchemyConfig(nullable=True))

    @classmethod
    def get_table_name(cls, details_dict: Dict[str, Any]) -> str:
        """Generate Trials table name"""
        return f"{cls.__table_type__.value}"
