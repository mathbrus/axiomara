from enum import Enum

class CandleFocus(Enum):
    """
    Elements of an OHLCV Candle
    """
    
    OPEN = "open"
    HIGH = "high"
    LOW = "low"
    CLOSE = "close"
    VOLUME = "volume"

    def __str__(self):
        return f"{self.name.lower()}"

class OrderStatus(Enum):
    """
    Order status
    """

    PENDING = "pending"
    SUBMITTED = "submitted"
    PARTIALLY_FILLED = "partially_filled"
    FILLED = "filled"
    EXPIRED = "expired"
    CANCELED = "canceled"
    FAILED = "failed"

    def __str__(self):
        return f"{self.name.lower()}"
    

class OrderDirection(Enum):
    """
    Order direction
    """

    LONG = "long"
    SHORT = "short"

    def __str__(self):
        return f"{self.name.lower()}"
    

class OrderType(Enum):
    """
    Order type
    """

    LIMIT = "limit"
    MARKET = "market"

    def __str__(self):
        return f"{self.name.lower()}"
    

class OrderTIF(Enum):
    """
    Order time in force
    """

    GTC = "gtc"
    day = "day"

    def __str__(self):
        return f"{self.name.lower()}"