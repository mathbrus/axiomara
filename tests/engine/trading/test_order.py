"""Unit tests for the order module."""

import pytest
from unittest.mock import patch

from deepalpharesearch.trading.enums import (
    OperationStatus,
    OperationType,
    OrderDirection,
    OrderType,
    OrderTIF,
)
from deepalpharesearch.trading.exceptions import TradingOperationError
from deepalpharesearch.trading.order import Order


class TestOrder:
    """Test cases for Order class."""

    def test_order_initialization_market_order(self):
        """Test order initialization with market order."""
        # Arrange
        pair = "BTC/USD"
        direction = OrderDirection.LONG
        qty = 1.5
        exchange = "binance"

        # Act
        order = Order(
            pair=pair,
            direction=direction,
            qty=qty,
            exchange=exchange
        )

        # Assert
        assert order.type == OperationType.ORDER
        assert order.pair == pair
        assert order.base_asset == "BTC"
        assert order.quote_asset == "USD"
        assert order.direction == direction
        assert order.qty == qty
        assert order.order_type == OrderType.MARKET
        assert order.time_in_force == OrderTIF.GTC
        assert order.exchange == exchange
        assert order.order_price is None
        assert order.filled_price is None
        assert order.slippage is None
        assert order.status == OperationStatus.PENDING

    def test_order_initialization_limit_order(self):
        """Test order initialization with limit order."""
        # Arrange
        pair = "ETH/USD"
        direction = OrderDirection.SHORT
        qty = 2.0
        price = 2000.0
        exchange = "coinbase"
        order_type = OrderType.LIMIT

        # Act
        order = Order(
            pair=pair,
            direction=direction,
            qty=qty,
            price=price,
            exchange=exchange,
            order_type=order_type
        )

        # Assert
        assert order.order_type == OrderType.LIMIT
        assert order.order_price == price
        assert order.time_in_force == OrderTIF.GTC

    def test_order_initialization_with_custom_parameters(self):
        """Test order initialization with custom time_in_force and creation_ts."""
        # Arrange
        pair = "ADA/USD"
        direction = OrderDirection.LONG
        qty = 100.0
        price = 0.5
        exchange = "kraken"
        time_in_force = OrderTIF.day
        creation_ts = 1234567890

        # Act
        order = Order(
            pair=pair,
            direction=direction,
            qty=qty,
            price=price,
            exchange=exchange,
            order_type=OrderType.LIMIT,
            time_in_force=time_in_force,
            creation_ts=creation_ts
        )

        # Assert
        assert order.time_in_force == time_in_force
        assert order.creation_ts == creation_ts

    def test_order_initialization_price_with_market_order_converts_to_limit(self):
        """Test that providing price with market order converts it to limit order."""
        # Arrange
        pair = "BTC/USD"
        direction = OrderDirection.LONG
        qty = 1.0
        price = 50000.0
        exchange = "binance"

        # Act
        order = Order(
            pair=pair,
            direction=direction,
            qty=qty,
            price=price,
            exchange=exchange,
            order_type=OrderType.MARKET
        )

        # Assert
        assert order.order_type == OrderType.LIMIT
        assert order.order_price == price

    def test_order_initialization_limit_order_without_price_raises_error(self):
        """Test that limit order without price raises TradingOperationError."""
        # Arrange
        pair = "BTC/USD"
        direction = OrderDirection.LONG
        qty = 1.0
        exchange = "binance"

        # Act & Assert
        with pytest.raises(TradingOperationError) as exc_info:
            Order(
                pair=pair,
                direction=direction,
                qty=qty,
                exchange=exchange,
                order_type=OrderType.LIMIT
            )
        
        assert "Price is required for LIMIT orders" in str(exc_info.value)

    def test_mark_as_filled_market_order(self):
        """Test marking a market order as filled."""
        # Arrange
        order = Order(
            pair="BTC/USD",
            direction=OrderDirection.LONG,
            qty=1.0,
            exchange="binance"
        )
        order.submit()
        filled_price = 50000.0
        fee = 10.0
        timestamp = 1234567890

        # Act
        order.mark_as_filled(filled_price=filled_price, fee=fee, timestamp=timestamp)

        # Assert
        assert order.filled_price == filled_price
        assert order.fee == fee
        assert order.status == OperationStatus.FILLED
        assert order.termination_ts == timestamp
        assert order.slippage is None  # No slippage for market orders

    def test_mark_as_filled_limit_order_with_slippage(self):
        """Test marking a limit order as filled with slippage calculation."""
        # Arrange
        order = Order(
            pair="ETH/USD",
            direction=OrderDirection.SHORT,
            qty=2.0,
            price=2000.0,
            exchange="coinbase",
            order_type=OrderType.LIMIT
        )
        order.submit()
        filled_price = 1950.0  # Better price than limit
        fee = 5.0
        timestamp = 1234567890

        # Act
        order.mark_as_filled(filled_price=filled_price, fee=fee, timestamp=timestamp)

        # Assert
        assert order.filled_price == filled_price
        assert order.fee == fee
        assert order.status == OperationStatus.FILLED
        assert order.termination_ts == timestamp
        assert order.slippage == -50.0  # filled_price - order_price

    def test_mark_as_filled_limit_order_positive_slippage(self):
        """Test marking a limit order as filled with positive slippage."""
        # Arrange
        order = Order(
            pair="BTC/USD",
            direction=OrderDirection.LONG,
            qty=1.0,
            price=50000.0,
            exchange="binance",
            order_type=OrderType.LIMIT
        )
        order.submit()
        filled_price = 50100.0  # Worse price than limit
        fee = 15.0

        # Act
        order.mark_as_filled(filled_price=filled_price, fee=fee)

        # Assert
        assert order.slippage == 100.0  # filled_price - order_price

    def test_mark_as_filled_without_timestamp(self):
        """Test marking as filled without timestamp (uses current time)."""
        # Arrange
        order = Order(
            pair="BTC/USD",
            direction=OrderDirection.LONG,
            qty=1.0,
            exchange="binance"
        )
        order.submit()
        filled_price = 50000.0
        fee = 10.0
        current_time = 1234567890

        # Act
        with patch('deepalpharesearch.trading.trading_operation.datetime') as mock_datetime:
            mock_datetime.now.return_value.timestamp.return_value = current_time
            order.mark_as_filled(filled_price=filled_price, fee=fee)

        # Assert
        assert order.termination_ts == current_time

    def test_mark_as_filled_invalid_status_raises_error(self):
        """Test that marking as filled from non-SUBMITTED status raises error."""
        # Arrange
        order = Order(
            pair="BTC/USD",
            direction=OrderDirection.LONG,
            qty=1.0,
            exchange="binance"
        )
        # Order is in PENDING status, not SUBMITTED

        # Act & Assert
        with pytest.raises(TradingOperationError) as exc_info:
            order.mark_as_filled(filled_price=50000.0, fee=10.0)
        
        assert "Cannot mark an operation as filled that is not in SUBMITTED status" in str(exc_info.value)

    def test_order_inheritance_from_trading_operation(self):
        """Test that Order properly inherits from TradingOperation."""
        # Arrange
        order = Order(
            pair="BTC/USD",
            direction=OrderDirection.LONG,
            qty=1.0,
            exchange="binance"
        )

        # Act
        order.submit()
        order.cancel()

        # Assert
        assert order.status == OperationStatus.CANCELED
        assert order.previous_status == OperationStatus.SUBMITTED

