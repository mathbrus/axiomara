"""Unit tests for the risk manager module."""

from unittest.mock import Mock, patch

from deepalpharesearch.trading.enums import OrderDirection, OrderType
from deepalpharesearch.trading.order import Order
from deepalpharesearch.trading.portfolio import Portfolio
from deepalpharesearch.trading.position import Position
from deepalpharesearch.trading.risk_manager import RiskManager


class TestRiskManager:
    """Test cases for RiskManager class."""

    def test_risk_manager_initialization(self):
        """Test that RiskManager initializes correctly."""
        # Arrange
        portfolio_currency = "USD"

        # Act
        risk_manager = RiskManager(portfolio_currency)

        # Assert
        assert risk_manager.portfolio_currency == portfolio_currency
        assert risk_manager.max_single_exposure is None
        assert risk_manager.max_open_orders is None
        assert risk_manager.global_take_profit is None
        assert risk_manager.global_stop_loss is None
        assert risk_manager._exposures == {}
        assert risk_manager._balances == {}
        assert risk_manager._realized_pnl == {}
        assert risk_manager._unrealized_pnl == {}
        assert risk_manager._current_market_prices is None
        assert risk_manager._current_cycle_timestamp is None

    def test_set_max_single_exposure(self):
        """Test setting maximum single exposure."""
        # Arrange
        risk_manager = RiskManager("USD")
        max_exposure = 0.2

        # Act
        risk_manager.set_max_single_exposure(max_exposure)

        # Assert
        assert risk_manager.max_single_exposure == max_exposure

    def test_set_max_open_orders(self):
        """Test setting maximum open orders."""
        # Arrange
        risk_manager = RiskManager("USD")
        max_orders = 10

        # Act
        risk_manager.set_max_open_orders(max_orders)

        # Assert
        assert risk_manager.max_open_orders == max_orders

    def test_set_individual_take_profit(self):
        """Test setting individual take profit."""
        # Arrange
        risk_manager = RiskManager("USD")
        take_profit = 0.2

        # Act
        risk_manager.set_individual_take_profit(take_profit)

        # Assert
        assert risk_manager.individual_take_profit == take_profit

    def test_set_individual_stop_loss(self):
        """Test setting individual stop loss."""
        # Arrange
        risk_manager = RiskManager("USD")
        stop_loss = -0.1

        # Act
        risk_manager.set_individual_stop_loss(stop_loss)

        # Assert
        assert risk_manager.individual_stop_loss == stop_loss

    def test_update_market_prices(self):
        """Test updating market prices."""
        # Arrange
        risk_manager = RiskManager("USD")
        market_prices = {"BTC": 50000.0, "ETH": 3000.0, "USD": 1.0}

        # Act
        risk_manager.update_market_prices(market_prices)

        # Assert
        assert risk_manager._current_market_prices == market_prices

    def test_update_cycle_timestamp(self):
        """Test updating cycle timestamp."""
        # Arrange
        risk_manager = RiskManager("USD")
        timestamp = 1234567890

        # Act
        risk_manager.update_cycle_timestamp(timestamp)

        # Assert
        assert risk_manager._current_cycle_timestamp == timestamp

    def test_update_pnl_no_guardrail_orders(self):
        """Test update_pnl when no guardrail orders are needed."""
        # Arrange
        risk_manager = RiskManager("USD")
        risk_manager.set_individual_take_profit(0.2)
        risk_manager.set_individual_stop_loss(-0.1)
        risk_manager.update_cycle_timestamp(1234567890)
        risk_manager.update_market_prices({"BTC": 50000.0, "USD": 1.0})

        portfolio = Mock(spec=Portfolio)
        position = Mock(spec=Position)
        position.id = "pos1"
        position.realised_pnl = 100.0
        position.get_unrealized_pnl.return_value = 500.0
        position.value = 10000.0
        position.pair = "BTC/USD"
        position.exchange = "binance"
        position.qty = 0.2
        portfolio.positions = [position]

        # Act
        orders = risk_manager.update_pnl(portfolio)

        # Assert
        assert orders == []
        assert risk_manager._realized_pnl[1234567890]["pos1"] == 100.0
        assert risk_manager._unrealized_pnl[1234567890]["pos1"] == 500.0

    def test_update_pnl_take_profit_triggered(self):
        """Test update_pnl when take profit is triggered."""
        # Arrange
        risk_manager = RiskManager("USD")
        risk_manager.set_individual_take_profit(0.2)
        risk_manager.set_individual_stop_loss(-0.1)
        risk_manager.update_cycle_timestamp(1234567890)
        risk_manager.update_market_prices({"BTC": 50000.0, "USD": 1.0})

        portfolio = Mock(spec=Portfolio)
        position = Mock(spec=Position)
        position.id = "pos1"
        position.realised_pnl = 100.0
        position.get_unrealized_pnl.return_value = 3000.0  # 30% profit
        position.value = 10000.0
        position.pair = "BTC/USD"
        position.exchange = "binance"
        position.qty = 0.2
        portfolio.positions = [position]

        # Act
        orders = risk_manager.update_pnl(portfolio)

        # Assert
        assert len(orders) == 1
        order = orders[0]
        assert isinstance(order, Order)
        assert order.pair == "BTC/USD"
        assert order.direction == OrderDirection.SHORT
        assert order.qty == 0.2
        assert order.order_type == OrderType.MARKET
        assert order.exchange == "binance"
        assert order.creation_ts == 1234567890

    def test_update_pnl_stop_loss_triggered(self):
        """Test update_pnl when stop loss is triggered."""
        # Arrange
        risk_manager = RiskManager("USD")
        risk_manager.set_individual_take_profit(0.2)
        risk_manager.set_individual_stop_loss(-0.1)
        risk_manager.update_cycle_timestamp(1234567890)
        risk_manager.update_market_prices({"BTC": 50000.0, "USD": 1.0})

        portfolio = Mock(spec=Portfolio)
        position = Mock(spec=Position)
        position.id = "pos1"
        position.realised_pnl = 100.0
        position.get_unrealized_pnl.return_value = -1500.0  # -15% loss
        position.value = 10000.0
        position.pair = "BTC/USD"
        position.exchange = "binance"
        position.qty = 0.2
        portfolio.positions = [position]

        # Act
        orders = risk_manager.update_pnl(portfolio)

        # Assert
        assert len(orders) == 1
        order = orders[0]
        assert order.direction == OrderDirection.SHORT
        assert order.qty == 0.2

    def test_update_pnl_multiple_positions(self):
        """Test update_pnl with multiple positions."""
        # Arrange
        risk_manager = RiskManager("USD")
        risk_manager.set_individual_take_profit(0.2)
        risk_manager.set_individual_stop_loss(-0.1)
        risk_manager.update_cycle_timestamp(1234567890)
        risk_manager.update_market_prices({"BTC": 50000.0, "ETH": 3000.0, "USD": 1.0})

        portfolio = Mock(spec=Portfolio)
        position1 = Mock(spec=Position)
        position1.id = "pos1"
        position1.realised_pnl = 100.0
        position1.get_unrealized_pnl.return_value = 500.0  # No trigger
        position1.value = 10000.0
        position1.pair = "BTC/USD"
        position1.exchange = "binance"
        position1.qty = 0.2

        position2 = Mock(spec=Position)
        position2.id = "pos2"
        position2.realised_pnl = 50.0
        position2.get_unrealized_pnl.return_value = 3000.0  # Take profit triggered
        position2.value = 10000.0
        position2.pair = "ETH/USD"
        position2.exchange = "coinbase"
        position2.qty = 3.33

        portfolio.positions = [position1, position2]

        # Act
        orders = risk_manager.update_pnl(portfolio)

        # Assert
        assert len(orders) == 1  # Only position2 triggers
        order = orders[0]
        assert order.pair == "ETH/USD"
        assert order.exchange == "coinbase"

    def test_update_exposures_no_violations(self):
        """Test update_exposures when no exposure violations occur."""
        # Arrange
        risk_manager = RiskManager("USD")
        risk_manager.set_max_single_exposure(0.5)
        risk_manager.update_cycle_timestamp(1234567890)
        risk_manager.update_market_prices({"BTC": 50000.0, "ETH": 3000.0, "USD": 1.0})

        portfolio = Mock(spec=Portfolio)
        portfolio.get_total_value.return_value = 100000.0
        portfolio.get_exposures.return_value = {"BTC": 0.3, "ETH": 0.2}
        portfolio.get_all_balances.return_value = {
            "BTC": 0.6,
            "ETH": 6.67,
            "USD": 50000.0,
        }
        portfolio.positions = []

        # Act
        orders = risk_manager.update_exposures(portfolio)

        # Assert
        assert orders == []
        assert risk_manager._exposures[1234567890] == {"BTC": 0.3, "ETH": 0.2}
        assert risk_manager._balances[1234567890] == {
            "BTC": 0.6,
            "ETH": 6.67,
            "USD": 50000.0,
        }

    def test_update_exposures_violation_triggered(self):
        """Test update_exposures when exposure violation is triggered."""
        # Arrange
        risk_manager = RiskManager("USD")
        risk_manager.set_max_single_exposure(0.3)
        risk_manager.update_cycle_timestamp(1234567890)
        risk_manager.update_market_prices({"BTC": 50000.0, "USD": 1.0})

        portfolio = Mock(spec=Portfolio)
        portfolio.get_total_value.return_value = 100000.0
        portfolio.get_exposures.return_value = {"BTC": 0.5}  # Exceeds 0.3 limit
        portfolio.get_all_balances.return_value = {"BTC": 1.0, "USD": 50000.0}

        position = Mock(spec=Position)
        position.pair = "BTC/USD"
        position.exchange = "binance"
        position.qty = 1.0
        portfolio.positions = [position]

        # Act
        orders = risk_manager.update_exposures(portfolio)

        # Assert
        assert len(orders) == 1
        order = orders[0]
        assert isinstance(order, Order)
        assert order.pair == "BTC/USD"
        assert order.direction == OrderDirection.SHORT
        assert order.order_type == OrderType.MARKET
        assert order.exchange == "binance"

    def test_update_exposures_multiple_assets_violation(self):
        """Test update_exposures with multiple assets exceeding limits."""
        # Arrange
        risk_manager = RiskManager("USD")
        risk_manager.set_max_single_exposure(0.2)
        risk_manager.update_cycle_timestamp(1234567890)
        risk_manager.update_market_prices({"BTC": 50000.0, "ETH": 3000.0, "USD": 1.0})

        portfolio = Mock(spec=Portfolio)
        portfolio.get_total_value.return_value = 100000.0
        portfolio.get_exposures.return_value = {
            "BTC": 0.4,
            "ETH": 0.3,
        }  # Both exceed 0.2 limit
        portfolio.get_all_balances.return_value = {
            "BTC": 0.8,
            "ETH": 10.0,
            "USD": 50000.0,
        }

        btc_position = Mock(spec=Position)
        btc_position.pair = "BTC/USD"
        btc_position.exchange = "binance"
        btc_position.qty = 0.8

        eth_position = Mock(spec=Position)
        eth_position.pair = "ETH/USD"
        eth_position.exchange = "coinbase"
        eth_position.qty = 10.0

        portfolio.positions = [btc_position, eth_position]

        # Act
        orders = risk_manager.update_exposures(portfolio)

        # Assert
        assert len(orders) >= 2  # Should have orders for both assets
        btc_orders = [o for o in orders if o.pair == "BTC/USD"]
        eth_orders = [o for o in orders if o.pair == "ETH/USD"]
        assert len(btc_orders) > 0
        assert len(eth_orders) > 0

    def test_validate_orders_within_limit(self):
        """Test validate_orders when within order limit."""
        # Arrange
        risk_manager = RiskManager("USD")
        risk_manager.set_max_open_orders(10)

        orders = [
            Order("BTC/USD", OrderDirection.LONG, 1.0, "binance") for _ in range(5)
        ]

        # Act
        validated_orders = risk_manager.validate_orders(orders)

        # Assert
        assert len(validated_orders) == 5
        assert validated_orders == orders

    def test_validate_orders_exceeds_limit(self):
        """Test validate_orders when exceeding order limit."""
        # Arrange
        risk_manager = RiskManager("USD")
        risk_manager.set_max_open_orders(3)

        orders = [
            Order("BTC/USD", OrderDirection.LONG, 1.0, "binance") for _ in range(5)
        ]
        # Set different creation timestamps
        for i, order in enumerate(orders):
            order.creation_ts = 1000 + i

        # Act
        validated_orders = risk_manager.validate_orders(orders)

        # Assert
        assert len(validated_orders) == 3
        # Should keep the 3 most recent orders (highest timestamps)
        expected_timestamps = [1002, 1003, 1004]
        actual_timestamps = [order.creation_ts for order in validated_orders]
        assert sorted(actual_timestamps) == expected_timestamps

    def test_validate_orders_no_limit_set(self):
        """Test validate_orders when no limit is set."""
        # Arrange
        risk_manager = RiskManager("USD")
        # max_open_orders is None

        orders = [
            Order("BTC/USD", OrderDirection.LONG, 1.0, "binance") for _ in range(10)
        ]

        # Act
        validated_orders = risk_manager.validate_orders(orders)

        # Assert
        assert len(validated_orders) == 10
        assert validated_orders == orders

    def test_update_pnl_logging(self):
        """Test that update_pnl logs guardrail order creation."""
        # Arrange
        risk_manager = RiskManager("USD")
        risk_manager.set_individual_take_profit(0.2)
        risk_manager.set_individual_stop_loss(-0.1)
        risk_manager.update_cycle_timestamp(1234567890)
        risk_manager.update_market_prices({"BTC": 50000.0, "USD": 1.0})

        portfolio = Mock(spec=Portfolio)
        position = Mock(spec=Position)
        position.id = "pos1"
        position.realised_pnl = 100.0
        position.get_unrealized_pnl.return_value = 3000.0  # 30% profit
        position.value = 10000.0
        position.pair = "BTC/USD"
        position.exchange = "binance"
        position.qty = 0.2
        portfolio.positions = [position]

        # Act
        with patch.object(risk_manager.logger, "info") as mock_info:
            orders = risk_manager.update_pnl(portfolio)

        # Assert
        assert len(orders) == 1
        mock_info.assert_called_once()
        info_call_args = mock_info.call_args[0][0]
        assert "Generated pnl guardrail order" in info_call_args
        assert "BTC/USD" in info_call_args

    def test_update_exposures_logging(self):
        """Test that update_exposures logs guardrail order creation."""
        # Arrange
        risk_manager = RiskManager("USD")
        risk_manager.set_max_single_exposure(0.3)
        risk_manager.update_cycle_timestamp(1234567890)
        risk_manager.update_market_prices({"BTC": 50000.0, "USD": 1.0})

        portfolio = Mock(spec=Portfolio)
        portfolio.get_total_value.return_value = 100000.0
        portfolio.get_exposures.return_value = {"BTC": 0.5}  # Exceeds limit
        portfolio.get_all_balances.return_value = {"BTC": 1.0, "USD": 50000.0}

        position = Mock(spec=Position)
        position.pair = "BTC/USD"
        position.exchange = "binance"
        position.qty = 1.0
        portfolio.positions = [position]

        # Act
        with patch.object(risk_manager.logger, "info") as mock_info:
            orders = risk_manager.update_exposures(portfolio)

        # Assert
        assert len(orders) == 1
        mock_info.assert_called_once()
        info_call_args = mock_info.call_args[0][0]
        assert "Generated" in info_call_args
        assert "exposure guardrail orders" in info_call_args
        assert "BTC" in info_call_args
