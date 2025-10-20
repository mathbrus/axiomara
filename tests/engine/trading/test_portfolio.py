"""Unit tests for the portfolio module."""

import pytest

from deepalpharesearch.trading.enums import OrderDirection
from deepalpharesearch.trading.portfolio import Portfolio
from deepalpharesearch.trading.position import Position
from deepalpharesearch.trading.order import Order
from deepalpharesearch.trading.transfer import Transfer


class TestPortfolio:
    """Test cases for Portfolio class."""

    def test_portfolio_initialization(self):
        """Test that Portfolio initializes correctly."""
        # Arrange
        initial_balances = {"binance": 10000.0, "coinbase": 5000.0}
        portfolio_currency = "USD"

        # Act
        portfolio = Portfolio(
            initial_balances=initial_balances,
            portfolio_currency=portfolio_currency
        )

        # Assert
        assert portfolio.portfolio_currency == portfolio_currency
        assert portfolio.portfolio_currency_balances == initial_balances
        assert len(portfolio.open_positions) == 0
        assert len(portfolio.closed_positions) == 0

    def test_account_for_filled_operation_long_order(self):
        """Test accounting for a filled LONG order."""
        # Arrange
        portfolio = Portfolio(
            initial_balances={"binance": 10000.0},
            portfolio_currency="USD"
        )
        
        order = Order(
            pair="BTC/USD",
            direction=OrderDirection.LONG,
            qty=1.0,
            exchange="binance"
        )
        order.submit()
        order.mark_as_filled(filled_price=50000.0, fee=50.0)

        # Act
        portfolio.account_for_filled_operation(order)

        # Assert
        assert len(portfolio.open_positions) == 1
        position = portfolio.open_positions[0]
        assert position.exchange == "binance"
        assert position.base_asset == "BTC"
        assert position.qty == 0.95  # 1.0 - 0.05 (fee in base asset)
        assert position.avg_price == 50000.0
        assert portfolio.portfolio_currency_balances["binance"] == 5000.0  # 10000 - 50000

    def test_account_for_filled_operation_short_order(self):
        """Test accounting for a filled SHORT order."""
        # Arrange
        portfolio = Portfolio(
            initial_balances={"binance": 10000.0},
            portfolio_currency="USD"
        )
        
        # First create a position to short against
        position = Position("binance", "BTC/USD", qty=2.0, price=50000.0)
        portfolio._open_positions["binance"]["BTC"] = position
        
        order = Order(
            pair="BTC/USD",
            direction=OrderDirection.SHORT,
            qty=1.0,
            exchange="binance"
        )
        order.submit()
        order.mark_as_filled(filled_price=45000.0, fee=25.0)

        # Act
        portfolio.account_for_filled_operation(order)

        # Assert
        assert portfolio.open_positions[0].qty == 1.0  # 2.0 - 1.0
        assert portfolio.portfolio_currency_balances["binance"] == 14475.0  # 10000 + 45000 - 25

    def test_account_for_filled_operation_transfer(self):
        # Arrange
        portfolio = Portfolio(
            initial_balances={"binance": 10000.0, "coinbase": 5000.0},
            portfolio_currency="USD"
        )
        
        transfer = Transfer(
            asset="USD",
            from_exchange="binance",
            to_exchange="coinbase",
            qty=2000.0
        )
        transfer.submit()
        transfer.mark_as_completed(fee=10.0)

        # Act
        portfolio.account_for_filled_operation(transfer)

        # Assert
        assert portfolio.portfolio_currency_balances["binance"] == 7990.0  # 10000 - 2000 - 10
        assert portfolio.portfolio_currency_balances["coinbase"] == 7000.0  # 5000 + 2000

    def test_account_for_filled_operation_invalid_status_raises_error(self):
        """Test that accounting for non-filled operation raises AssertionError."""
        # Arrange
        portfolio = Portfolio(
            initial_balances={"binance": 10000.0},
            portfolio_currency="USD"
        )
        
        order = Order(
            pair="BTC/USD",
            direction=OrderDirection.LONG,
            qty=1.0,
            exchange="binance"
        )
        # Order is in PENDING status, not FILLED

        # Act & Assert
        with pytest.raises(AssertionError):
            portfolio.account_for_filled_operation(order)

    def test_get_balance_specific_exchange_portfolio_currency(self):
        """Test getting balance for portfolio currency on specific exchange."""
        # Arrange
        portfolio = Portfolio(
            initial_balances={"binance": 10000.0, "coinbase": 5000.0},
            portfolio_currency="USD"
        )

        # Act
        balance = portfolio.get_balance(asset="USD", exchange="binance")

        # Assert
        assert balance == 10000.0

    def test_get_balance_specific_exchange_other_asset(self):
        """Test getting balance for non-portfolio currency on specific exchange."""
        # Arrange
        portfolio = Portfolio(
            initial_balances={"binance": 10000.0},
            portfolio_currency="USD"
        )
        
        # Create a position
        position = Position("binance", "BTC/USD", qty=1.5, price=50000.0)
        portfolio._open_positions["binance"]["BTC"] = position

        # Act
        balance = portfolio.get_balance(asset="BTC", exchange="binance")

        # Assert
        assert balance == 1.5

    def test_get_balance_specific_exchange_asset_not_found(self):
        """Test getting balance for asset not found on exchange."""
        # Arrange
        portfolio = Portfolio(
            initial_balances={"binance": 10000.0},
            portfolio_currency="USD"
        )

        # Act
        balance = portfolio.get_balance(asset="ETH", exchange="binance")

        # Assert
        assert balance == 0.0

    def test_get_balance_specific_exchange_exchange_not_found(self):
        """Test getting balance for exchange not found."""
        # Arrange
        portfolio = Portfolio(
            initial_balances={"binance": 10000.0},
            portfolio_currency="USD"
        )

        # Act
        balance = portfolio.get_balance(asset="BTC", exchange="coinbase")

        # Assert
        assert balance == 0.0

    def test_get_balance_all_exchanges_portfolio_currency(self):
        """Test getting balance for portfolio currency across all exchanges."""
        # Arrange
        portfolio = Portfolio(
            initial_balances={"binance": 10000.0, "coinbase": 5000.0},
            portfolio_currency="USD"
        )

        # Act
        balance = portfolio.get_balance(asset="USD")

        # Assert
        assert balance == 15000.0

    def test_get_balance_all_exchanges_other_asset(self):
        """Test getting balance for non-portfolio currency across all exchanges."""
        # Arrange
        portfolio = Portfolio(
            initial_balances={"binance": 10000.0, "coinbase": 5000.0},
            portfolio_currency="USD"
        )
        
        # Create positions on different exchanges
        btc_binance = Position("binance", "BTC/USD", qty=1.0, price=50000.0)
        btc_coinbase = Position("coinbase", "BTC/USD", qty=0.5, price=50000.0)
        portfolio._open_positions["binance"]["BTC"] = btc_binance
        portfolio._open_positions["coinbase"]["BTC"] = btc_coinbase

        # Act
        balance = portfolio.get_balance(asset="BTC")

        # Assert
        assert balance == 1.5

    def test_get_all_balances(self):
        """Test getting all balances in the portfolio."""
        # Arrange
        portfolio = Portfolio(
            initial_balances={"binance": 10000.0, "coinbase": 5000.0},
            portfolio_currency="USD"
        )
        
        # Create positions
        btc_position = Position("binance", "BTC/USD", qty=1.0, price=50000.0)
        eth_position = Position("coinbase", "ETH/USD", qty=10.0, price=3000.0)
        portfolio._open_positions["binance"]["BTC"] = btc_position
        portfolio._open_positions["coinbase"]["ETH"] = eth_position

        # Act
        balances = portfolio.get_all_balances()

        # Assert
        assert balances["USD"] == 15000.0
        assert balances["BTC"] == 1.0
        assert balances["ETH"] == 10.0

    def test_get_total_value(self):
        """Test calculating total portfolio value."""
        # Arrange
        portfolio = Portfolio(
            initial_balances={"binance": 10000.0},
            portfolio_currency="USD"
        )
        
        # Create positions
        btc_position = Position("binance", "BTC/USD", qty=1.0, price=50000.0)
        eth_position = Position("binance", "ETH/USD", qty=10.0, price=3000.0)
        portfolio._open_positions["binance"]["BTC"] = btc_position
        portfolio._open_positions["binance"]["ETH"] = eth_position
        
        market_prices = {"BTC": 60000.0, "ETH": 3500.0, "USD": 1.0}

        # Act
        total_value = portfolio.get_total_value(market_prices)

        # Assert
        expected_value = 10000.0 + (1.0 * 60000.0) + (10.0 * 3500.0)
        assert total_value == expected_value

    def test_get_total_value_missing_asset_raises_error(self):
        """Test that get_total_value raises error for missing asset in market prices."""
        # Arrange
        portfolio = Portfolio(
            initial_balances={"binance": 10000.0},
            portfolio_currency="USD"
        )
        
        btc_position = Position("binance", "BTC/USD", qty=1.0, price=50000.0)
        portfolio._open_positions["binance"]["BTC"] = btc_position
        
        market_prices = {"ETH": 3000.0, "USD": 1.0}  # Missing BTC

        # Act & Assert
        with pytest.raises(ValueError) as exc_info:
            portfolio.get_total_value(market_prices)
        
        assert "Asset BTC not found in market prices" in str(exc_info.value)

    def test_get_exposures(self):
        """Test getting portfolio exposures."""
        # Arrange
        portfolio = Portfolio(
            initial_balances={"binance": 10000.0},
            portfolio_currency="USD"
        )
        
        # Create positions
        btc_position = Position("binance", "BTC/USD", qty=1.0, price=50000.0)
        eth_position = Position("binance", "ETH/USD", qty=10.0, price=3000.0)
        portfolio._open_positions["binance"]["BTC"] = btc_position
        portfolio._open_positions["binance"]["ETH"] = eth_position
        
        market_prices = {"BTC": 60000.0, "ETH": 3500.0, "USD": 1.0}
        total_portfolio_value = 10000.0 + 60000.0 + 35000.0  # 105000

        # Act
        exposures = portfolio.get_exposures(market_prices, total_portfolio_value)

        # Assert
        expected_btc_exposure = (1.0 * 60000.0) / total_portfolio_value
        expected_eth_exposure = (10.0 * 3500.0) / total_portfolio_value
        assert exposures["BTC"] == expected_btc_exposure
        assert exposures["ETH"] == expected_eth_exposure

    def test_open_positions_property(self):
        """Test the open_positions property."""
        # Arrange
        portfolio = Portfolio(
            initial_balances={"binance": 10000.0},
            portfolio_currency="USD"
        )
        
        btc_position = Position("binance", "BTC/USD", qty=1.0, price=50000.0)
        eth_position = Position("coinbase", "ETH/USD", qty=10.0, price=3000.0)
        portfolio._open_positions["binance"]["BTC"] = btc_position
        portfolio._open_positions["coinbase"]["ETH"] = eth_position

        # Act
        open_positions = portfolio.open_positions

        # Assert
        assert len(open_positions) == 2
        assert btc_position in open_positions
        assert eth_position in open_positions

    def test_closed_positions_property(self):
        """Test the closed_positions property."""
        # Arrange
        portfolio = Portfolio(
            initial_balances={"binance": 10000.0},
            portfolio_currency="USD"
        )
        
        btc_position = Position("binance", "BTC/USD", qty=0.0, price=50000.0)
        eth_position = Position("coinbase", "ETH/USD", qty=0.0, price=3000.0)
        portfolio._closed_positions["binance"]["BTC"] = btc_position
        portfolio._closed_positions["coinbase"]["ETH"] = eth_position

        # Act
        closed_positions = portfolio.closed_positions

        # Assert
        assert len(closed_positions) == 2
        assert btc_position in closed_positions
        assert eth_position in closed_positions

    def test_positions_property(self):
        """Test the positions property (open + closed)."""
        # Arrange
        portfolio = Portfolio(
            initial_balances={"binance": 10000.0},
            portfolio_currency="USD"
        )
        
        open_position = Position("binance", "BTC/USD", qty=1.0, price=50000.0)
        closed_position = Position("coinbase", "ETH/USD", qty=0.0, price=3000.0)
        portfolio._open_positions["binance"]["BTC"] = open_position
        portfolio._closed_positions["coinbase"]["ETH"] = closed_position

        # Act
        all_positions = portfolio.positions

        # Assert
        assert len(all_positions) == 2
        assert open_position in all_positions
        assert closed_position in all_positions

    def test_close_position(self):
        """Test closing a position."""
        # Arrange
        portfolio = Portfolio(
            initial_balances={"binance": 10000.0},
            portfolio_currency="USD"
        )
        
        btc_position = Position("binance", "BTC/USD", qty=1.0, price=50000.0)
        portfolio._open_positions["binance"]["BTC"] = btc_position

        # Act
        portfolio._close_position("binance", "BTC")

        # Assert
        assert len(portfolio.open_positions) == 0
        assert len(portfolio.closed_positions) == 1
        assert portfolio.closed_positions[0] == btc_position

    def test_positions_exists(self):
        """Test checking if a position exists."""
        # Arrange
        portfolio = Portfolio(
            initial_balances={"binance": 10000.0},
            portfolio_currency="USD"
        )
        
        btc_position = Position("binance", "BTC/USD", qty=1.0, price=50000.0)
        portfolio._open_positions["binance"]["BTC"] = btc_position

        # Act & Assert
        assert portfolio._positions_exists("binance", "BTC") is True
        assert portfolio._positions_exists("binance", "ETH") is False
        assert portfolio._positions_exists("coinbase", "BTC") is False

    def test_account_for_filled_operation_long_order_creates_position(self):
        """Test that LONG order creates position if it doesn't exist."""
        # Arrange
        portfolio = Portfolio(
            initial_balances={"binance": 10000.0},
            portfolio_currency="USD"
        )
        
        order = Order(
            pair="BTC/USD",
            direction=OrderDirection.LONG,
            qty=1.0,
            exchange="binance"
        )
        order.submit()
        order.mark_as_filled(filled_price=50000.0, fee=50.0)

        # Act
        portfolio.account_for_filled_operation(order)

        # Assert
        assert len(portfolio.open_positions) == 1
        position = portfolio.open_positions[0]
        assert position.exchange == "binance"
        assert position.base_asset == "BTC"
        assert position.pair == "BTC/USD"

    def test_account_for_filled_operation_position_closes_when_qty_zero(self):
        """Test that position is closed when quantity becomes zero."""
        # Arrange
        portfolio = Portfolio(
            initial_balances={"binance": 10000.0},
            portfolio_currency="USD"
        )
        
        # Create a position with small quantity
        position = Position("binance", "BTC/USD", qty=0.0000001, price=50000.0)
        portfolio._open_positions["binance"]["BTC"] = position
        
        order = Order(
            pair="BTC/USD",
            direction=OrderDirection.SHORT,
            qty=0.0000001,
            exchange="binance"
        )
        order.submit()
        order.mark_as_filled(filled_price=50000.0, fee=0.0)

        # Act
        portfolio.account_for_filled_operation(order)

        # Assert
        assert len(portfolio.open_positions) == 0
        assert len(portfolio.closed_positions) == 1
