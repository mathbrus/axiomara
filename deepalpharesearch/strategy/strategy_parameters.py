"""Base strategy parameters implementation.

This module provides the base class for strategy parameters, defining common
configuration options shared across all strategies. It uses Pydantic for parameter
validation and type checking.
"""

from pydantic import BaseModel, Field

from deepalpharesearch.trading.enums import CandleFocus
from deepalpharesearch.trading.order import OrderType, OrderTIF


class BaseStrategyParameters(BaseModel):
    """Base class for strategy parameters.

    This class defines the common configuration parameters that all
    trading strategies must support. It provides default values for
    optional parameters and enforces type validation through Pydantic.

    Attributes
    ----------
        candle_focus: Which candle value to use for signals.
            Defaults to 'close'.
        order_type: Type of orders to place.
            Defaults to 'limit'.
        time_in_force: Time-in-force setting for orders.
            Defaults to 'gtc' (Good Till Cancelled).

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
