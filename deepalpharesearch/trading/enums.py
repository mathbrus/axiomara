from enum import Enum


class FeeType(Enum):
    """Type of fee for a trading operation.

    This enum represents the different types of fees
    that can be applied to a trading operation.

    Attributes
    ----------
        MAKER (str): Maker fee.
        TAKER (str): Taker fee.

    """

    MAKER = "maker"
    TAKER = "taker"

    def __str__(self):
        return f"{self.name.lower()}"


class CandleFocus(Enum):
    """Elements of an OHLCV (Open, High, Low, Close, Volume) candle.

    This enum represents the different price points and volume data
    available in a market candle. Each value corresponds to a specific
    data point in the candle structure.

    Attributes
    ----------
        OPEN (str): Opening price of the candle period.
        HIGH (str): Highest price reached during the candle period.
        LOW (str): Lowest price reached during the candle period.
        CLOSE (str): Closing price of the candle period.
        VOLUME (str): Trading volume during the candle period.

    """

    OPEN = "open"
    HIGH = "high"
    LOW = "low"
    CLOSE = "close"
    VOLUME = "volume"

    def __str__(self):
        return f"{self.name.lower()}"


class OperationStatus(Enum):
    """Status of a trading operation in its lifecycle.

    This enum represents the different states a trading operation can be in,
    from its creation to its final state (filled or canceled). Used for
    orders, transfers, and other trading operations.

    Attributes
    ----------
        PENDING (str): Operation has been created but not yet submitted.
        SUBMITTED (str): Operation has been submitted to the exchange.
        FILLED (str): Operation has been completely filled.
        CANCELED (str): Operation has been canceled before being filled.

    """

    PENDING = "pending"
    SUBMITTED = "submitted"
    FILLED = "filled"
    CANCELED = "canceled"

    def __str__(self):
        return f"{self.name.lower()}"


class OrderDirection(Enum):
    """Direction of a trading order.

    This enum represents whether an order is to buy (long) or
    sell (short) an asset.

    Attributes
    ----------
        LONG (str): Buy order, expecting price to increase.
        SHORT (str): Sell order, expecting price to decrease.

    """

    LONG = "long"
    SHORT = "short"

    def __str__(self):
        return f"{self.name.lower()}"


class OrderType(Enum):
    """Type of a trading order.

    This enum represents the different types of orders that can be
    placed on an exchange.

    Attributes
    ----------
        LIMIT (str): Order to buy/sell at a specific price or better.
        MARKET (str): Order to buy/sell at the current market price.

    """

    LIMIT = "limit"
    MARKET = "market"

    def __str__(self):
        return f"{self.name.lower()}"


class OrderTIF(Enum):
    """Time in force for a trading order.

    This enum represents how long an order should remain active
    before being automatically canceled.

    Attributes
    ----------
        GTC (str): Good Till Canceled - order remains active until filled
            or manually canceled.
        day (str): Day order - order is canceled at the end of the trading day
            if not filled.

    """

    GTC = "gtc"
    day = "day"

    def __str__(self):
        return f"{self.name.lower()}"


class RunningMode(Enum):
    """Running mode of the strategy.

    This enum represents the different modes in which the strategy can run.
    """

    BACKTESTING = "backtesting"
    LIVE = "live"

    def __str__(self):
        return f"{self.name.lower()}"


class RebalancingStrategy(Enum):
    """Rebalancing strategy of the strategy.

    This enum represents the different strategies to use for base currency rebalancing.
    """

    UNIFORM = "uniform"
    NONE = "none"

    def __str__(self):
        return f"{self.name.lower()}"


class OperationType(Enum):
    """Operation type.

    This enum represents the different possible operation types.
    """

    ORDER = "order"
    TRANSFER = "transfer"

    def __str__(self):
        return f"{self.name.lower()}"
