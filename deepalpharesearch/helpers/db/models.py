from pydantic import Field
from typing import Dict, Any
from deepalpharesearch.helpers.db.pydantic_models import DBModel, SQLAlchemyConfig
from deepalpharesearch.helpers.db.table_types import TableType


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
        """Generate Performance table name using strategy, experiment and trial"""
        strategy_name = details_dict.get('strategy_name')
        experiment_id = details_dict.get('experiment_id')
        trial_id = details_dict.get('trial_id')
        
        if not strategy_name or not experiment_id or not trial_id:
            raise ValueError("Strategy name, experiment ID and trial ID are required for Performance table names")
            
        return f"{strategy_name}.{experiment_id}.{trial_id}.{cls.__table_type__.value}"
