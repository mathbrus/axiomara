from deepalpharesearch.trading.enums import (
    OperationType,
    OrderSide,
    OrderTIF,
    OrderType,
    TradingFeeType,
)
from deepalpharesearch.trading.exceptions import TradingOperationError
from deepalpharesearch.trading.trading_operation import TradingOperation
from deepalpharesearch.trading.utils import split_pair


class Order(TradingOperation):
    """Represents a trading order in the system.

    This class handles order creation, status management, and execution
    tracking for trading operations. It inherits common functionality from
    TradingOperation and adds order-specific attributes and methods for
    managing buy and sell orders across different exchanges.

    Attributes:
    ----------
        type: The operation type, always set to OperationType.ORDER.
        pair: Trading pair (e.g., 'BTC/USD').
        base_asset: The base asset of the trading pair.
        quote_asset: The quote asset of the trading pair.
        side: Order side (BUY/SELL).
        qty: Quantity of the base asset to trade.
        order_type: Order type (LIMIT/MARKET).
        time_in_force: Time in force setting.
        exchange: Exchange name.
        id: Unique identifier for the order.
        creation_ts: Timestamp when the order was created.
        order_price: Price in terms of the quote asset at submit-time.
        filled_price: Actual execution price in terms of the quote asset at trade-time.
        slippage: Slippage of the order.
        status: Current status of the order.
        previous_status: Previous status of the order.
        fee: Trading fee for the order.
        trading_fee_type: Type of trading fee for the order (MAKER/TAKER).
        termination_ts: Timestamp when the order was terminated.

    Note:
    ----
        If price is not provided, the order is a market order.
        If time_in_force is not provided, the order is a good till canceled order.
        If order_type is not provided, the order is a market order.

        If both price is set and market order is specified,
        the order becomes a LIMIT order.

    """

    type = OperationType.ORDER

    def __init__(
        self,
        pair: str,
        side: OrderSide,
        qty: float,
        exchange: str,
        order_type: OrderType = OrderType.MARKET,
        price: float = None,
        time_in_force: OrderTIF = OrderTIF.GTC,
        creation_ts: int = None,
        trading_fee_type: TradingFeeType = TradingFeeType.TAKER,
    ):
        """Initialize a new order.

        Args:
        ----
            pair: Trading pair (e.g., 'BTC/USD').
            side: Order side (BUY/SELL).
            price: Order price in terms of the quote asset.
            qty: Order quantity of the base asset.
            order_type: Order type (LIMIT/MARKET).
            time_in_force: Time in force setting.
            exchange: Exchange name.
            creation_ts: Timestamp when the order was created.
            trading_fee_type: Type of trading fee for the order (MAKER/TAKER).

        """
        if price is None and order_type == OrderType.LIMIT:
            raise TradingOperationError("Price is required for LIMIT orders.")
        if price is not None and order_type == OrderType.MARKET:
            order_type = OrderType.LIMIT

        # Initialize parent class with qty and creation_ts
        super().__init__(qty=qty, creation_ts=creation_ts)

        # Order-specific attributes
        self.pair = pair
        self.base_asset, self.quote_asset = split_pair(self.pair)
        self.side = side
        self.order_type = order_type
        self.time_in_force = time_in_force
        self.exchange = exchange
        self.trading_fee_type = trading_fee_type

        # Price-related attributes
        self.order_price = price
        self.filled_price = None
        self.slippage = None

    def mark_as_filled(
        self, filled_price: float, fee: float, timestamp: int = None
    ) -> None:
        """Mark the order as filled.

        Updates the order with its execution details and changes its status
        to FILLED.

        Args:
        ----
            filled_price: The actual execution price at which the
                order was filled.
            fee: Trading fee for the order.
            timestamp: Unix timestamp when the order was filled.
                If not provided, uses the current time.

        Raises:
        ------
            TradingOperationError: If the order is not in SUBMITTED status.

        """
        self.filled_price = filled_price
        if self.order_type == OrderType.LIMIT:
            self.slippage = self.filled_price - self.order_price
        # Call parent's mark_as_completed method
        super().mark_as_completed(fee=fee, timestamp=timestamp)
