"""Base strategy parameters implementation.

This module provides the base class for strategy parameters, defining
common configuration options shared across all strategies.
"""

from pydantic import BaseModel, Field

from trading.enums import CandleFocus
from trading.order import OrderType, OrderTIF


class BaseStrategyParameters(BaseModel):
    """Base class for strategy parameters.

    This class defines the common configuration parameters that all
    trading strategies must support.
    """

    # Required parameters for all strategies

    # Optional parameters with defaults
    candle_focus: str = Field(
        CandleFocus.CLOSE.value, description="Which candle value to use for signals"
    )
    order_type: OrderType = Field(OrderType.LIMIT, description="Order type to use")
    time_in_force: OrderTIF = Field(
        OrderTIF.GTC, description="Time-in-force for orders"
    )

    def __init__(
        self,
        candle_focus: str = "close",
        order_type: str = "limit",
        time_in_force: str = "gtc",
    ) -> None:
        """Initialize base strategy parameters.

        Args:
        ----
            candle_focus: Which candle price to use for analysis.
            order_type: Type of orders to place (limit/market).
            time_in_force: Time in force setting for orders.

        """
        super().__init__(
            candle_focus=candle_focus,
            order_type=order_type,
            time_in_force=time_in_force,
        )
