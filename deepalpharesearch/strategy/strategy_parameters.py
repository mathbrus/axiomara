from pydantic import BaseModel, Field

from trading.enums import CandleFocus
from trading.order import OrderType, OrderTIF


class BaseStrategyParameters(BaseModel):
    """Base parameters that all strategies need"""

    # Required parameters for all strategies

    # Optional parameters with defaults
    candle_focus: str = Field(
        CandleFocus.CLOSE.value, description="Which candle value to use for signals"
    )
    order_type: OrderType = Field(OrderType.LIMIT, description="Order type to use")
    time_in_force: OrderTIF = Field(
        OrderTIF.GTC, description="Time-in-force for orders"
    )
