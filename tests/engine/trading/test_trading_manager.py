"""Unit tests for the trading manager module."""

from unittest.mock import Mock, patch

from deepalpharesearch.trading.enums import (
    OrderSide,
    OrderType,
    RunningMode,
    TradingFeeType,
)
from deepalpharesearch.trading.fees import NETWORK_FEES, TRADING_FEES, WITHDRAWAL_FEES
from deepalpharesearch.trading.order import Order
from deepalpharesearch.trading.portfolio import Portfolio
from deepalpharesearch.trading.trading_manager import TradingManager
from deepalpharesearch.trading.transfer import Transfer


class TestTradingManager:
    """Test cases for TradingManager class."""

    def test_trading_manager_initialization(self):
        """Test that TradingManager initializes correctly."""
        # Arrange
        portfolio = Mock(spec=Portfolio)
        running_mode = RunningMode.BACKTESTING

        # Act
        trading_manager = TradingManager(portfolio=portfolio, running_mode=running_mode)

        # Assert
        assert trading_manager.portfolio == portfolio
        assert trading_manager.running_mode == running_mode
        assert trading_manager.total_fees_paid == 0.0
        assert len(trading_manager.orderbook.pending_operations) == 0
        assert len(trading_manager.transferbook.pending_operations) == 0

    def test_add_orders(self):
        """Test adding orders to the orderbook."""
        # Arrange
        portfolio = Mock(spec=Portfolio)
        trading_manager = TradingManager(
            portfolio=portfolio, running_mode=RunningMode.BACKTESTING
        )

        orders = [
            Order("BTC/USD", OrderSide.BUY, 1.0, "binance"),
            Order("ETH/USD", OrderSide.SELL, 2.0, "coinbase"),
        ]

        # Act
        trading_manager.add_orders(orders)

        # Assert
        assert len(trading_manager.orderbook.pending_operations) == 2
        assert orders[0] in trading_manager.orderbook.pending_operations
        assert orders[1] in trading_manager.orderbook.pending_operations

    def test_add_transfers(self):
        """Test adding transfers to the transferbook."""
        # Arrange
        portfolio = Mock(spec=Portfolio)
        trading_manager = TradingManager(
            portfolio=portfolio, running_mode=RunningMode.BACKTESTING
        )

        transfers = [
            Transfer("USD", "binance", "coinbase", 1000.0),
            Transfer("BTC", "coinbase", "binance", 0.5),
        ]

        # Act
        trading_manager.add_transfers(transfers)

        # Assert
        assert len(trading_manager.transferbook.pending_operations) == 2
        assert transfers[0] in trading_manager.transferbook.pending_operations
        assert transfers[1] in trading_manager.transferbook.pending_operations

    def test_cancel_orders(self):
        """Test canceling orders."""
        # Arrange
        portfolio = Mock(spec=Portfolio)
        trading_manager = TradingManager(
            portfolio=portfolio, running_mode=RunningMode.BACKTESTING
        )

        orders = [
            Order("BTC/USD", OrderSide.BUY, 1.0, "binance"),
            Order("ETH/USD", OrderSide.SELL, 2.0, "coinbase"),
        ]
        trading_manager.add_orders(orders)
        timestamp = 1234567890

        # Act
        trading_manager.cancel_orders(orders, timestamp)

        # Assert
        for order in orders:
            assert order.status.value == "canceled"
            assert order.termination_ts == timestamp

    def test_submit_all_pending_orders_without_data(self):
        """Test submitting all pending orders without market data."""
        # Arrange
        portfolio = Mock(spec=Portfolio)
        trading_manager = TradingManager(
            portfolio=portfolio, running_mode=RunningMode.BACKTESTING
        )

        orders = [
            Order("BTC/USD", OrderSide.BUY, 1.0, "binance"),
            Order("ETH/USD", OrderSide.SELL, 2.0, "coinbase"),
        ]
        trading_manager.add_orders(orders)

        # Act
        trading_manager.submit_all_pending_orders()

        # Assert
        assert len(trading_manager.orderbook.submitted_operations) == 2
        for order in trading_manager.orderbook.submitted_operations:
            assert order.status.value == "submitted"

    def test_submit_all_pending_orders_with_data(self):
        """Test submitting all pending orders with market data for simulation."""
        # Arrange
        portfolio = Mock(spec=Portfolio)
        trading_manager = TradingManager(
            portfolio=portfolio, running_mode=RunningMode.BACKTESTING
        )

        order = Order("BTC/USD", OrderSide.BUY, 1.0, "binance")
        trading_manager.add_orders([order])

        # Mock market data
        mock_data = Mock()
        mock_data.get_value_from_candle.return_value = (None, 50000.0)
        mock_data.last_timestamp = 1234567890

        # Act
        with patch.object(
            trading_manager, "_simulate_orders_execution"
        ) as mock_simulate:
            trading_manager.submit_all_pending_orders(data=mock_data)

        # Assert
        mock_simulate.assert_called_once_with(mock_data)

    def test_submit_all_pending_transfers(self):
        """Test submitting all pending transfers."""
        # Arrange
        portfolio = Mock(spec=Portfolio)
        trading_manager = TradingManager(
            portfolio=portfolio, running_mode=RunningMode.BACKTESTING
        )

        transfers = [
            Transfer("USD", "binance", "coinbase", 1000.0),
            Transfer("BTC", "coinbase", "binance", 0.5),
        ]
        trading_manager.add_transfers(transfers)
        timestamp = 1234567890

        # Act
        with patch.object(
            trading_manager, "_simulate_transfers_execution"
        ) as mock_simulate:
            trading_manager.submit_all_pending_transfers(
                RunningMode.BACKTESTING, timestamp
            )

        # Assert
        assert len(trading_manager.transferbook.submitted_operations) == 2
        for transfer in trading_manager.transferbook.submitted_operations:
            assert transfer.status.value == "submitted"

        mock_simulate.assert_called_once_with(timestamp)

    def test_has_sufficient_funding_long_order_sufficient(self):
        """Test funding check for BUY order with sufficient funds."""
        # Arrange
        portfolio = Mock(spec=Portfolio)
        trading_manager = TradingManager(
            portfolio=portfolio, running_mode=RunningMode.BACKTESTING
        )

        order = Order("BTC/USD", OrderSide.BUY, 1.0, "binance")
        order.quote_asset = "USD"
        portfolio.get_balance.return_value = 60000.0  # Sufficient funds
        fee = 10.0
        execution_price = 50000.0

        # Act
        has_funding = trading_manager._has_sufficient_funding(
            order, fee, execution_price
        )

        # Assert
        assert has_funding is True
        portfolio.get_balance.assert_called_once_with(asset="USD", exchange="binance")

    def test_has_sufficient_funding_long_order_insufficient(self):
        """Test funding check for BUY order with insufficient funds."""
        # Arrange
        portfolio = Mock(spec=Portfolio)
        trading_manager = TradingManager(
            portfolio=portfolio, running_mode=RunningMode.BACKTESTING
        )

        order = Order("BTC/USD", OrderSide.BUY, 1.0, "binance")
        order.quote_asset = "USD"
        portfolio.get_balance.return_value = 40000.0  # Insufficient funds
        fee = 10.0
        execution_price = 50000.0

        # Act
        has_funding = trading_manager._has_sufficient_funding(
            order, fee, execution_price
        )

        # Assert
        assert has_funding is False

    def test_has_sufficient_funding_short_order_sufficient(self):
        """Test funding check for SELL order with sufficient funds."""
        # Arrange
        portfolio = Mock(spec=Portfolio)
        trading_manager = TradingManager(
            portfolio=portfolio, running_mode=RunningMode.BACKTESTING
        )

        order = Order("BTC/USD", OrderSide.SELL, 1.0, "binance")
        order.base_asset = "BTC"
        portfolio.get_balance.return_value = 2.0  # Sufficient BTC
        fee = 0.01

        # Act
        has_funding = trading_manager._has_sufficient_funding(order, fee)

        # Assert
        assert has_funding is True
        portfolio.get_balance.assert_called_once_with(asset="BTC", exchange="binance")

    def test_has_sufficient_funding_short_order_insufficient(self):
        """Test funding check for SELL order with insufficient funds."""
        # Arrange
        portfolio = Mock(spec=Portfolio)
        trading_manager = TradingManager(
            portfolio=portfolio, running_mode=RunningMode.BACKTESTING
        )

        order = Order("BTC/USD", OrderSide.SELL, 1.0, "binance")
        order.base_asset = "BTC"
        portfolio.get_balance.return_value = 0.5  # Insufficient BTC
        fee = 0.01

        # Act
        has_funding = trading_manager._has_sufficient_funding(order, fee)

        # Assert
        assert has_funding is False

    def test_has_sufficient_funding_transfer_sufficient(self):
        """Test funding check for transfer with sufficient funds."""
        # Arrange
        portfolio = Mock(spec=Portfolio)
        trading_manager = TradingManager(
            portfolio=portfolio, running_mode=RunningMode.BACKTESTING
        )

        transfer = Transfer("USD", "binance", "coinbase", 1000.0)
        portfolio.get_balance.return_value = 2000.0  # Sufficient funds
        fee = 5.0

        # Act
        has_funding = trading_manager._has_sufficient_funding(transfer, fee)

        # Assert
        assert has_funding is True

    def test_has_sufficient_funding_transfer_insufficient(self):
        """Test funding check for transfer with insufficient funds."""
        # Arrange
        portfolio = Mock(spec=Portfolio)
        trading_manager = TradingManager(
            portfolio=portfolio, running_mode=RunningMode.BACKTESTING
        )

        transfer = Transfer("USD", "binance", "coinbase", 1000.0)
        portfolio.get_balance.return_value = 500.0  # Insufficient funds
        fee = 5.0

        # Act
        has_funding = trading_manager._has_sufficient_funding(transfer, fee)

        # Assert
        assert has_funding is False

    def test_simulate_execution_price_market_order(self):
        """Test execution price simulation for market order."""
        # Arrange
        portfolio = Mock(spec=Portfolio)
        trading_manager = TradingManager(
            portfolio=portfolio, running_mode=RunningMode.BACKTESTING
        )

        order = Order(
            "BTC/USD", OrderSide.BUY, 1.0, "binance", order_type=OrderType.MARKET
        )

        mock_data = Mock()
        mock_data.get_value_from_candle.return_value = (None, 50000.0)
        mock_data.last_timestamp = 1234567890

        # Act
        price, timestamp = trading_manager._simulate_execution_price(order, mock_data)

        # Assert
        assert price == 50000.0
        assert timestamp == 1234567890
        mock_data.get_value_from_candle.assert_called_once_with(
            "binance", "BTC/USD", "close", index=-1
        )

    def test_simulate_execution_price_limit_order_long_executable(self):
        """Test execution price simulation for executable BUY limit order."""
        # Arrange
        portfolio = Mock(spec=Portfolio)
        trading_manager = TradingManager(
            portfolio=portfolio, running_mode=RunningMode.BACKTESTING
        )

        order = Order(
            "BTC/USD",
            OrderSide.BUY,
            1.0,
            "binance",
            price=50000.0,
            order_type=OrderType.LIMIT,
        )

        mock_data = Mock()
        mock_data.get_value_from_candle.return_value = (
            None,
            49000.0,
        )  # Price below limit
        mock_data.last_timestamp = 1234567890

        # Act
        price, timestamp = trading_manager._simulate_execution_price(order, mock_data)

        # Assert
        assert price == 49000.0
        assert timestamp == 1234567890

    def test_simulate_execution_price_limit_order_long_not_executable(self):
        """Test execution price simulation for non-executable BUY limit order."""
        # Arrange
        portfolio = Mock(spec=Portfolio)
        trading_manager = TradingManager(
            portfolio=portfolio, running_mode=RunningMode.BACKTESTING
        )

        order = Order(
            "BTC/USD",
            OrderSide.BUY,
            1.0,
            "binance",
            price=50000.0,
            order_type=OrderType.LIMIT,
        )

        mock_data = Mock()
        mock_data.get_value_from_candle.return_value = (
            None,
            51000.0,
        )  # Price above limit
        mock_data.last_timestamp = 1234567890

        # Act
        price, timestamp = trading_manager._simulate_execution_price(order, mock_data)

        # Assert
        assert price is None
        assert timestamp is None

    def test_simulate_execution_price_limit_order_short_executable(self):
        """Test execution price simulation for executable SELL limit order."""
        # Arrange
        portfolio = Mock(spec=Portfolio)
        trading_manager = TradingManager(
            portfolio=portfolio, running_mode=RunningMode.BACKTESTING
        )

        order = Order(
            "BTC/USD",
            OrderSide.SELL,
            1.0,
            "binance",
            price=50000.0,
            order_type=OrderType.LIMIT,
        )

        mock_data = Mock()
        mock_data.get_value_from_candle.return_value = (
            None,
            51000.0,
        )  # Price above limit
        mock_data.last_timestamp = 1234567890

        # Act
        price, timestamp = trading_manager._simulate_execution_price(order, mock_data)

        # Assert
        assert price == 51000.0
        assert timestamp == 1234567890

    def test_simulate_execution_price_limit_order_short_not_executable(self):
        """Test execution price simulation for non-executable SELL limit order."""
        # Arrange
        portfolio = Mock(spec=Portfolio)
        trading_manager = TradingManager(
            portfolio=portfolio, running_mode=RunningMode.BACKTESTING
        )

        order = Order(
            "BTC/USD",
            OrderSide.SELL,
            1.0,
            "binance",
            price=50000.0,
            order_type=OrderType.LIMIT,
        )

        mock_data = Mock()
        mock_data.get_value_from_candle.return_value = (
            None,
            49000.0,
        )  # Price below limit
        mock_data.last_timestamp = 1234567890

        # Act
        price, timestamp = trading_manager._simulate_execution_price(order, mock_data)

        # Assert
        assert price is None
        assert timestamp is None

    def test_simulate_orders_execution_successful_fill(self):
        """Test order execution simulation with successful fill."""
        # Arrange
        portfolio = Mock(spec=Portfolio)
        trading_manager = TradingManager(
            portfolio=portfolio, running_mode=RunningMode.BACKTESTING
        )

        order = Order("BTC/USD", OrderSide.BUY, 1.0, "binance")
        trading_manager.add_orders([order])

        mock_data = Mock()
        mock_data.get_value_from_candle.return_value = (None, 50000.0)
        mock_data.last_timestamp = 1234567890

        # Act
        with patch.object(
            trading_manager, "_has_sufficient_funding", return_value=True
        ):
            trading_manager.submit_all_pending_orders(data=mock_data)

        # Assert
        assert len(trading_manager.orderbook.filled_operations) == 1
        assert trading_manager.orderbook.filled_operations[-1].filled_price == 50000.0

    def test_fee_calculation_uses_actual_fees_configuration(self):
        """Test that trading fee calculation uses the actual TRADING_FEES configuration."""
        # Arrange
        portfolio = Mock(spec=Portfolio)
        trading_manager = TradingManager(
            portfolio=portfolio, running_mode=RunningMode.BACKTESTING
        )

        # Create orders with different exchanges and trading fee types
        order1 = Order(
            "BTC/USD",
            OrderSide.BUY,
            1.0,
            "binance",
            trading_fee_type=TradingFeeType.TAKER,
        )
        order2 = Order(
            "ETH/USD",
            OrderSide.SELL,
            2.0,
            "coinbase",
            trading_fee_type=TradingFeeType.MAKER,
        )
        order3 = Order(
            "BTC/USD",
            OrderSide.BUY,
            0.5,
            "kraken",
            trading_fee_type=TradingFeeType.TAKER,
        )
        trading_manager.add_orders([order1, order2, order3])

        mock_data = Mock()
        mock_data.get_value_from_candle.return_value = (None, 50000.0)
        mock_data.last_timestamp = 1234567890

        # Act
        with patch.object(
            trading_manager, "_has_sufficient_funding", return_value=True
        ):
            trading_manager.submit_all_pending_orders(data=mock_data)

        # Assert - Calculate expected trading fees using actual TRADING_FEES configuration
        expected_fee1 = TRADING_FEES["binance"][TradingFeeType.TAKER] * 1.0 * 50000.0
        expected_fee2 = TRADING_FEES["coinbase"][TradingFeeType.MAKER] * 2.0 * 50000.0
        expected_fee3 = TRADING_FEES["kraken"][TradingFeeType.TAKER] * 0.5 * 50000.0
        expected_total_fee = expected_fee1 + expected_fee2 + expected_fee3

        assert trading_manager.total_fees_paid == expected_total_fee
        assert len(trading_manager.orderbook.filled_operations) == 3

        # Verify individual order fees
        assert trading_manager.orderbook.filled_operations[0].fee == expected_fee1
        assert trading_manager.orderbook.filled_operations[1].fee == expected_fee2
        assert trading_manager.orderbook.filled_operations[2].fee == expected_fee3

    def test_simulate_orders_execution_insufficient_funds(self):
        """Test order execution simulation with insufficient funds."""
        # Arrange
        portfolio = Mock(spec=Portfolio)
        trading_manager = TradingManager(
            portfolio=portfolio, running_mode=RunningMode.BACKTESTING
        )

        order = Order("BTC/USD", OrderSide.BUY, 1.0, "binance")
        trading_manager.add_orders([order])

        mock_data = Mock()
        mock_data.get_value_from_candle.return_value = (None, 50000.0)
        mock_data.last_timestamp = 1234567890

        # Act
        with patch.object(
            trading_manager, "_has_sufficient_funding", return_value=False
        ):
            trading_manager.submit_all_pending_orders(data=mock_data)

        # Assert
        assert len(trading_manager.orderbook.canceled_operations) == 1
        assert (
            trading_manager.orderbook.canceled_operations[-1].status.value == "canceled"
        )
        assert (
            trading_manager.orderbook.canceled_operations[-1].termination_ts
            == 1234567890
        )
        portfolio.account_for_filled_operation.assert_not_called()

    def test_simulate_orders_execution_not_in_execution_territory(self):
        """Test order execution simulation when order is not in execution territory."""
        # Arrange
        portfolio = Mock(spec=Portfolio)
        trading_manager = TradingManager(
            portfolio=portfolio, running_mode=RunningMode.BACKTESTING
        )

        order = Order(
            "BTC/USD",
            OrderSide.BUY,
            1.0,
            "binance",
            price=50000.0,
            order_type=OrderType.LIMIT,
        )
        trading_manager.add_orders([order])

        mock_data = Mock()
        mock_data.get_value_from_candle.return_value = (
            None,
            51000.0,
        )  # Price above limit
        mock_data.last_timestamp = 1234567890

        # Act
        trading_manager.submit_all_pending_orders(data=mock_data)

        # Assert
        assert len(trading_manager.orderbook.submitted_operations) == 1
        portfolio.account_for_filled_operation.assert_not_called()

    def test_simulate_transfers_execution_successful_completion(self):
        """Test transfer execution simulation with successful completion."""
        # Arrange
        portfolio = Mock(spec=Portfolio)
        trading_manager = TradingManager(
            portfolio=portfolio, running_mode=RunningMode.BACKTESTING
        )

        transfer = Transfer("USDT", "binance", "coinbase", 1000.0)
        trading_manager.add_transfers([transfer])
        timestamp = 1234567890

        # Calculate expected fee
        expected_fee = (
            WITHDRAWAL_FEES[transfer.from_exchange][transfer.asset]
            + NETWORK_FEES[transfer.asset]
        )

        # Act
        with patch.object(
            trading_manager, "_has_sufficient_funding", return_value=True
        ):
            trading_manager.submit_all_pending_transfers(
                RunningMode.BACKTESTING, timestamp
            )

        # Assert
        assert len(trading_manager.transferbook.filled_operations) == 1
        assert (
            trading_manager.transferbook.filled_operations[-1].status.value == "filled"
        )
        assert (
            trading_manager.transferbook.filled_operations[-1].termination_ts
            == timestamp
        )
        assert trading_manager.total_fees_paid == expected_fee
        assert trading_manager.transferbook.filled_operations[-1].fee == expected_fee

    def test_simulate_transfers_execution_insufficient_funds(self):
        """Test transfer execution simulation with insufficient funds."""
        # Arrange
        portfolio = Mock(spec=Portfolio)
        trading_manager = TradingManager(
            portfolio=portfolio, running_mode=RunningMode.BACKTESTING
        )

        transfer = Transfer("USDT", "binance", "coinbase", 1000.0)
        trading_manager.add_transfers([transfer])
        timestamp = 1234567890

        # Act
        with patch.object(
            trading_manager, "_has_sufficient_funding", return_value=False
        ):
            trading_manager.submit_all_pending_transfers(
                RunningMode.BACKTESTING, timestamp
            )

        # Assert
        assert len(trading_manager.transferbook.canceled_operations) == 1
        assert (
            trading_manager.transferbook.canceled_operations[-1].status.value
            == "canceled"
        )
        assert (
            trading_manager.transferbook.canceled_operations[-1].termination_ts
            == timestamp
        )
        # Fee should not be added to total_fees_paid when transfer is canceled
        assert trading_manager.total_fees_paid == 0.0
        portfolio.account_for_filled_operation.assert_not_called()
