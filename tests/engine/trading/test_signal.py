"""Unit tests for the signal module."""

from deepalpharesearch.trading.enums import OrderDirection, OrderTIF, OrderType
from deepalpharesearch.trading.order import Order
from deepalpharesearch.trading.signal import Signal


class TestSignal:
    """Test cases for Signal class."""

    def test_signal_initialization(self):
        """Test that Signal initializes correctly."""
        # Arrange
        pair = "BTC/USD"
        direction = OrderDirection.LONG
        qty = 1.0
        exchange = "binance"
        price = 50000.0
        order_creation_ts = 1234567890
        order_time_in_force = OrderTIF.day
        order_type = OrderType.LIMIT

        # Act
        signal = Signal(
            pair=pair,
            direction=direction,
            qty=qty,
            exchange=exchange,
            price=price,
            order_creation_ts=order_creation_ts,
            order_time_in_force=order_time_in_force,
            order_type=order_type,
        )

        # Assert
        assert signal.pair == pair
        assert signal.direction == direction
        assert signal.price == price
        assert signal.qty == qty
        assert signal.exchange == exchange
        assert signal.order_creation_ts == order_creation_ts
        assert signal.order_time_in_force == order_time_in_force
        assert signal.order_type == order_type

    def test_signal_initialization_with_defaults(self):
        """Test that Signal initializes with default values."""
        # Arrange
        pair = "ETH/USD"
        direction = OrderDirection.SHORT
        qty = 2.0
        exchange = "coinbase"

        # Act
        signal = Signal(pair=pair, direction=direction, qty=qty, exchange=exchange)

        # Assert
        assert signal.pair == pair
        assert signal.direction == direction
        assert signal.qty == qty
        assert signal.exchange == exchange
        assert signal.price is None
        assert signal.order_creation_ts is None
        assert signal.order_time_in_force == OrderTIF.GTC
        assert signal.order_type == OrderType.MARKET

    def test_signal_to_order_market_order(self):
        """Test converting signal to market order."""
        # Arrange
        signal = Signal(
            pair="BTC/USD",
            direction=OrderDirection.LONG,
            qty=1.0,
            exchange="binance",
            order_type=OrderType.MARKET,
        )

        # Act
        order = signal.to_order()

        # Assert
        assert isinstance(order, Order)
        assert order.pair == signal.pair
        assert order.direction == signal.direction
        assert order.qty == signal.qty
        assert order.exchange == signal.exchange
        assert order.order_type == signal.order_type
        assert order.time_in_force == signal.order_time_in_force
        assert order.order_price is None  # Market order has no price

    def test_signal_to_order_limit_order(self):
        """Test converting signal to limit order."""
        # Arrange
        signal = Signal(
            pair="ETH/USD",
            direction=OrderDirection.SHORT,
            qty=2.0,
            exchange="coinbase",
            price=3000.0,
            order_type=OrderType.LIMIT,
            order_time_in_force=OrderTIF.day,
        )

        # Act
        order = signal.to_order()

        # Assert
        assert isinstance(order, Order)
        assert order.pair == signal.pair
        assert order.direction == signal.direction
        assert order.qty == signal.qty
        assert order.exchange == signal.exchange
        assert order.order_type == signal.order_type
        assert order.time_in_force == signal.order_time_in_force
        assert order.order_price == signal.price

    def test_signal_to_order_with_creation_timestamp(self):
        """Test converting signal to order with creation timestamp."""
        # Arrange
        creation_ts = 1234567890
        signal = Signal(
            pair="ADA/USDT",
            direction=OrderDirection.LONG,
            qty=1000.0,
            exchange="kraken",
            order_creation_ts=creation_ts,
        )

        # Act
        order = signal.to_order()

        # Assert
        assert order.creation_ts == creation_ts

    def test_signal_to_order_without_creation_timestamp(self):
        """Test converting signal to order without creation timestamp."""
        # Arrange
        signal = Signal(
            pair="BTC/USD", direction=OrderDirection.LONG, qty=1.0, exchange="binance"
        )

        # Act
        order = signal.to_order()

        # Assert
        assert order.creation_ts is not None  # Should use current time

    def test_signal_with_different_directions(self):
        """Test signal creation with different order directions."""
        # Arrange & Act
        long_signal = Signal("BTC/USD", OrderDirection.LONG, 1.0, "binance")
        short_signal = Signal("BTC/USD", OrderDirection.SHORT, 1.0, "binance")

        # Assert
        assert long_signal.direction == OrderDirection.LONG
        assert short_signal.direction == OrderDirection.SHORT

    def test_signal_with_different_order_types(self):
        """Test signal creation with different order types."""
        # Arrange & Act
        market_signal = Signal(
            "BTC/USD", OrderDirection.LONG, 1.0, "binance", order_type=OrderType.MARKET
        )
        limit_signal = Signal(
            "BTC/USD",
            OrderDirection.LONG,
            1.0,
            "binance",
            price=50000.0,
            order_type=OrderType.LIMIT,
        )

        # Assert
        assert market_signal.order_type == OrderType.MARKET
        assert limit_signal.order_type == OrderType.LIMIT

    def test_signal_with_different_time_in_force(self):
        """Test signal creation with different time in force settings."""
        # Arrange & Act
        gtc_signal = Signal(
            "BTC/USD",
            OrderDirection.LONG,
            1.0,
            "binance",
            order_time_in_force=OrderTIF.GTC,
        )
        day_signal = Signal(
            "BTC/USD",
            OrderDirection.LONG,
            1.0,
            "binance",
            order_time_in_force=OrderTIF.day,
        )

        # Assert
        assert gtc_signal.order_time_in_force == OrderTIF.GTC
        assert day_signal.order_time_in_force == OrderTIF.day

    def test_signal_with_different_pairs(self):
        """Test signal creation with different trading pairs."""
        # Arrange & Act
        btc_signal = Signal("BTC/USD", OrderDirection.LONG, 1.0, "binance")
        eth_signal = Signal("ETH/BTC", OrderDirection.SHORT, 10.0, "coinbase")
        ada_signal = Signal("ADA/USDT", OrderDirection.LONG, 1000.0, "kraken")

        # Assert
        assert btc_signal.pair == "BTC/USD"
        assert eth_signal.pair == "ETH/BTC"
        assert ada_signal.pair == "ADA/USDT"

    def test_signal_with_different_exchanges(self):
        """Test signal creation with different exchanges."""
        # Arrange & Act
        binance_signal = Signal("BTC/USD", OrderDirection.LONG, 1.0, "binance")
        coinbase_signal = Signal("BTC/USD", OrderDirection.LONG, 1.0, "coinbase")
        kraken_signal = Signal("BTC/USD", OrderDirection.LONG, 1.0, "kraken")

        # Assert
        assert binance_signal.exchange == "binance"
        assert coinbase_signal.exchange == "coinbase"
        assert kraken_signal.exchange == "kraken"

    def test_signal_with_different_quantities(self):
        """Test signal creation with different quantities."""
        # Arrange & Act
        small_signal = Signal("BTC/USD", OrderDirection.LONG, 0.001, "binance")
        large_signal = Signal("BTC/USD", OrderDirection.LONG, 100.0, "binance")
        fractional_signal = Signal(
            "BTC/USD", OrderDirection.LONG, 0.00000001, "binance"
        )

        # Assert
        assert small_signal.qty == 0.001
        assert large_signal.qty == 100.0
        assert fractional_signal.qty == 0.00000001

    def test_signal_to_order_preserves_all_attributes(self):
        """Test that to_order preserves all signal attributes."""
        # Arrange
        signal = Signal(
            pair="BTC/USD",
            direction=OrderDirection.LONG,
            qty=1.5,
            exchange="binance",
            price=50000.0,
            order_creation_ts=1234567890,
            order_time_in_force=OrderTIF.day,
            order_type=OrderType.LIMIT,
        )

        # Act
        order = signal.to_order()

        # Assert
        assert order.pair == signal.pair
        assert order.direction == signal.direction
        assert order.qty == signal.qty
        assert order.exchange == signal.exchange
        assert order.order_price == signal.price
        assert order.creation_ts == signal.order_creation_ts
        assert order.time_in_force == signal.order_time_in_force
        assert order.order_type == signal.order_type

    def test_signal_with_price_and_market_order_type(self):
        """Test signal with price but market order type (should become limit order)."""
        # Arrange
        signal = Signal(
            pair="BTC/USD",
            direction=OrderDirection.LONG,
            qty=1.0,
            exchange="binance",
            price=50000.0,
            order_type=OrderType.MARKET,
        )

        # Act
        order = signal.to_order()

        # Assert
        # When price is provided with MARKET order type, it should become LIMIT
        assert order.order_type == OrderType.LIMIT
        assert order.order_price == 50000.0
