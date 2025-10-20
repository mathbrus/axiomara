"""Unit tests for the position module."""

from deepalpharesearch.trading.position import Position


class TestPosition:
    """Test cases for Position class."""

    def test_position_initialization(self):
        """Test that Position initializes correctly."""
        # Arrange
        exchange = "binance"
        pair = "BTC/USD"
        qty = 1.5
        price = 50000.0

        # Act
        position = Position(exchange=exchange, pair=pair, qty=qty, price=price)

        # Assert
        assert position.exchange == exchange
        assert position.pair == pair
        assert position.base_asset == "BTC"
        assert position.quote_asset == "USD"
        assert position.avg_price == price
        assert position.realised_pnl == 0.0
        assert len(position.id) > 0  # Should have generated an ID
        assert position._deltas_list == [qty]

    def test_position_initialization_default_price(self):
        """Test that Position initializes with default price."""
        # Arrange
        exchange = "coinbase"
        pair = "ETH/USD"
        qty = 10.0

        # Act
        position = Position(exchange=exchange, pair=pair, qty=qty)

        # Assert
        assert position.avg_price == 1.0  # Default price
        assert position.qty == qty

    def test_position_qty_property(self):
        """Test the qty property calculation."""
        # Arrange
        position = Position("binance", "BTC/USD", qty=1.0, price=50000.0)

        # Act
        position._deltas_list = [1.0, 0.5, -0.3, 0.2]

        # Assert
        assert position.qty == 1.4  # 1.0 + 0.5 - 0.3 + 0.2

    def test_position_value_property(self):
        """Test the value property calculation."""
        # Arrange
        position = Position("binance", "BTC/USD", qty=2.0, price=50000.0)

        # Act
        value = position.value

        # Assert
        assert value == 100000.0  # 2.0 * 50000.0

    def test_position_is_closed_property_true(self):
        """Test is_closed property when position is closed."""
        # Arrange
        position = Position("binance", "BTC/USD", qty=1.0, price=50000.0)

        # Act
        position._deltas_list = [1.0, -1.0]  # Net qty = 0

        # Assert
        assert position.is_closed is True

    def test_position_is_closed_property_false(self):
        """Test is_closed property when position is open."""
        # Arrange
        position = Position("binance", "BTC/USD", qty=1.0, price=50000.0)

        # Act
        position._deltas_list = [1.0, 0.5]  # Net qty = 1.5

        # Assert
        assert position.is_closed is False

    def test_position_is_closed_property_floating_point_tolerance(self):
        """Test is_closed property with floating point tolerance."""
        # Arrange
        position = Position("binance", "BTC/USD", qty=1.0, price=50000.0)

        # Act
        position._deltas_list = [1.0, -0.99999999]  # Very small positive qty

        # Assert
        assert (
            position.is_closed is True
        )  # Should be considered closed due to tolerance

    def test_apply_delta_positive_delta(self):
        """Test applying a positive delta (buying more)."""
        # Arrange
        position = Position("binance", "BTC/USD", qty=1.0, price=50000.0)
        initial_avg_price = position.avg_price
        initial_qty = position.qty

        # Act
        delta = 0.5
        new_price = 60000.0
        position.apply_delta(delta=delta, price=new_price)

        # Assert
        expected_avg_price = (initial_avg_price * initial_qty + new_price * delta) / (
            initial_qty + delta
        )
        assert position.avg_price == expected_avg_price
        assert position._deltas_list == [1.0, delta]
        assert position.realised_pnl == 0.0  # No realized PnL for positive delta

    def test_apply_delta_negative_delta(self):
        """Test applying a negative delta (selling)."""
        # Arrange
        position = Position("binance", "BTC/USD", qty=2.0, price=50000.0)
        initial_avg_price = position.avg_price
        initial_qty = position.qty

        # Act
        delta = -0.5
        sell_price = 60000.0
        position.apply_delta(delta=delta, price=sell_price)

        # Assert
        expected_realised_pnl = delta * (sell_price - initial_avg_price)
        assert position.realised_pnl == expected_realised_pnl
        assert (
            position.avg_price == initial_avg_price
        )  # Avg price unchanged for negative delta
        assert position._deltas_list == [2.0, delta]

    def test_apply_delta_multiple_operations(self):
        """Test applying multiple deltas."""
        # Arrange
        position = Position("binance", "BTC/USD", qty=1.0, price=50000.0)

        # Act
        position.apply_delta(delta=0.5, price=60000.0)  # Buy more at higher price
        position.apply_delta(delta=-0.3, price=55000.0)  # Sell some at medium price
        position.apply_delta(delta=0.2, price=45000.0)  # Buy more at lower price

        # Assert
        assert len(position._deltas_list) == 4  # Initial + 3 deltas
        assert position.qty == 1.4  # 1.0 + 0.5 - 0.3 + 0.2
        assert position.realised_pnl == -0.3 * (
            55000.0 - position.avg_price
        )  # Only negative delta affects realized PnL

    def test_apply_delta_realized_pnl_calculation(self):
        """Test realized PnL calculation with multiple sells."""
        # Arrange
        position = Position("binance", "BTC/USD", qty=2.0, price=50000.0)

        # Act
        position.apply_delta(delta=-0.5, price=60000.0)  # Sell at profit
        position.apply_delta(delta=-0.5, price=40000.0)  # Sell at loss

        # Assert
        expected_pnl = -0.5 * (60000.0 - 50000.0) + -0.5 * (40000.0 - 50000.0)
        assert position.realised_pnl == expected_pnl
        assert position.realised_pnl == 0.0  # Net realized PnL should be 0

    def test_get_unrealized_pnl(self):
        """Test getting unrealized PnL."""
        # Arrange
        position = Position("binance", "BTC/USD", qty=1.0, price=50000.0)
        market_prices = {"BTC": 60000.0}

        # Act
        unrealized_pnl = position.get_unrealized_pnl(market_prices)

        # Assert
        expected_pnl = 1.0 * (60000.0 - 50000.0)
        assert unrealized_pnl == expected_pnl

    def test_get_unrealized_pnl_negative(self):
        """Test getting negative unrealized PnL."""
        # Arrange
        position = Position("binance", "BTC/USD", qty=2.0, price=50000.0)
        market_prices = {"BTC": 45000.0}

        # Act
        unrealized_pnl = position.get_unrealized_pnl(market_prices)

        # Assert
        expected_pnl = 2.0 * (45000.0 - 50000.0)
        assert unrealized_pnl == expected_pnl

    def test_get_unrealized_pnl_zero(self):
        """Test getting zero unrealized PnL."""
        # Arrange
        position = Position("binance", "BTC/USD", qty=1.0, price=50000.0)
        market_prices = {"BTC": 50000.0}

        # Act
        unrealized_pnl = position.get_unrealized_pnl(market_prices)

        # Assert
        assert unrealized_pnl == 0.0

    def test_position_with_different_pairs(self):
        """Test position creation with different trading pairs."""
        # Arrange & Act
        btc_position = Position("binance", "BTC/USD", qty=1.0, price=50000.0)
        eth_position = Position("coinbase", "ETH/BTC", qty=10.0, price=0.08)
        ada_position = Position("kraken", "ADA/USDT", qty=1000.0, price=0.5)

        # Assert
        assert btc_position.base_asset == "BTC" and btc_position.quote_asset == "USD"
        assert eth_position.base_asset == "ETH" and eth_position.quote_asset == "BTC"
        assert ada_position.base_asset == "ADA" and ada_position.quote_asset == "USDT"

    def test_position_average_price_calculation_complex(self):
        """Test average price calculation with complex scenario."""
        # Arrange
        position = Position("binance", "BTC/USD", qty=1.0, price=50000.0)

        # Act - Buy more at different prices
        position.apply_delta(delta=1.0, price=60000.0)  # Buy 1 more at 60k
        position.apply_delta(delta=1.0, price=40000.0)  # Buy 1 more at 40k

        # Assert
        # Expected avg: (1*50000 + 1*60000 + 1*40000) / 3 = 50000
        assert position.avg_price == 50000.0
        assert position.qty == 3.0

    def test_position_realized_pnl_complex_scenario(self):
        """Test realized PnL with complex buy/sell scenario."""
        # Arrange
        position = Position("binance", "BTC/USD", qty=2.0, price=50000.0)

        # Act
        position.apply_delta(delta=1.0, price=60000.0)  # Buy more at 60k
        position.apply_delta(delta=-1.0, price=55000.0)  # Sell 1 at 55k (profit)
        position.apply_delta(delta=-1.0, price=45000.0)  # Sell 1 at 45k (loss)

        # Assert
        # Realized PnL from first sell: -1 * (55000 - 50000) = -5000
        # Realized PnL from second sell: -1 * (45000 - 50000) = 5000
        # Total realized PnL: -5000 + 5000 = 0
        assert position.realised_pnl == 0.0
