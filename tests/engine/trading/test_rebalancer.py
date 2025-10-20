"""Unit tests for the rebalancer module."""

from deepalpharesearch.trading.enums import RebalancingStrategy
from deepalpharesearch.trading.rebalancer import Rebalancer
from deepalpharesearch.trading.portfolio import Portfolio
from deepalpharesearch.trading.transfer import Transfer
from deepalpharesearch.trading.position import Position


class TestRebalancer:
    """Test cases for Rebalancer class."""

    def test_rebalancer_initialization(self):
        """Test that Rebalancer initializes correctly."""
        # Act
        rebalancer = Rebalancer()

        # Assert
        assert rebalancer.rebalance_exchanges == []
        assert rebalancer.rebalance_assets == []
        assert rebalancer.rebalancing_strategy is None
        assert rebalancer.rebalancing_strategy_margin == 0.0
        assert rebalancer._current_cycle_timestamp is None

    def test_set_rebalance_exchanges(self):
        """Test setting rebalance exchanges."""
        # Arrange
        rebalancer = Rebalancer()
        exchanges = ["binance", "coinbase", "kraken"]

        # Act
        rebalancer.set_rebalance_exchanges(exchanges)

        # Assert
        assert rebalancer.rebalance_exchanges == exchanges

    def test_set_rebalance_assets(self):
        """Test setting rebalance assets."""
        # Arrange
        rebalancer = Rebalancer()
        assets = ["USD", "BTC", "ETH"]

        # Act
        rebalancer.set_rebalance_assets(assets)

        # Assert
        assert rebalancer.rebalance_assets == assets

    def test_set_rebalancing_strategy(self):
        """Test setting rebalancing strategy."""
        # Arrange
        rebalancer = Rebalancer()
        strategy = RebalancingStrategy.UNIFORM

        # Act
        rebalancer.set_rebalancing_strategy(strategy)

        # Assert
        assert rebalancer.rebalancing_strategy == strategy

    def test_set_rebalancing_strategy_margin(self):
        """Test setting rebalancing strategy margin."""
        # Arrange
        rebalancer = Rebalancer()
        margin = 0.1

        # Act
        rebalancer.set_rebalancing_strategy_margin(margin)

        # Assert
        assert rebalancer.rebalancing_strategy_margin == margin

    def test_update_rebalancing_none_strategy(self):
        """Test update_rebalancing with NONE strategy."""
        # Arrange
        rebalancer = Rebalancer()
        rebalancer.set_rebalancing_strategy(RebalancingStrategy.NONE)
        
        portfolio = Portfolio(
            initial_balances={"binance": 1000.0, "coinbase": 1000.0},
            portfolio_currency="USD"
        )

        # Act
        transfers = rebalancer.update_rebalancing(portfolio)

        # Assert
        assert transfers == []

    def test_update_rebalancing_uniform_strategy_no_rebalancing_needed(self):
        """Test update_rebalancing with UNIFORM strategy when no rebalancing is needed."""
        # Arrange
        rebalancer = Rebalancer()
        rebalancer.set_rebalancing_strategy(RebalancingStrategy.UNIFORM)
        rebalancer.set_rebalance_exchanges(["binance", "coinbase"])
        rebalancer.set_rebalance_assets(["USD"])
        rebalancer.set_rebalancing_strategy_margin(100.0)  # High margin
        
        # Create portfolio with equal balances on both exchanges
        portfolio = Portfolio(
            initial_balances={"binance": 500.0, "coinbase": 500.0},
            portfolio_currency="USD"
        )

        # Act
        transfers = rebalancer.update_rebalancing(portfolio)

        # Assert
        assert transfers == []

    def test_update_rebalancing_uniform_strategy_single_transfer(self):
        """Test update_rebalancing with UNIFORM strategy requiring single transfer."""
        # Arrange
        rebalancer = Rebalancer()
        rebalancer.set_rebalancing_strategy(RebalancingStrategy.UNIFORM)
        rebalancer.set_rebalance_exchanges(["binance", "coinbase"])
        rebalancer.set_rebalance_assets(["USD"])
        rebalancer.set_rebalancing_strategy_margin(50.0)
        
        # Create portfolio with uneven USD distribution
        portfolio = Portfolio(
            initial_balances={"binance": 800.0, "coinbase": 200.0},
            portfolio_currency="USD"
        )

        # Act
        transfers = rebalancer.update_rebalancing(portfolio)

        # Assert
        assert len(transfers) == 1
        transfer = transfers[0]
        assert isinstance(transfer, Transfer)
        assert transfer.asset == "USD"
        assert transfer.from_exchange == "binance"
        assert transfer.to_exchange == "coinbase"
        assert transfer.qty == 300.0  # 800 - 500 (target balance)

    def test_update_rebalancing_uniform_strategy_multiple_transfers(self):
        """Test update_rebalancing with UNIFORM strategy requiring multiple transfers."""
        # Arrange
        rebalancer = Rebalancer()
        rebalancer.set_rebalancing_strategy(RebalancingStrategy.UNIFORM)
        rebalancer.set_rebalance_exchanges(["binance", "coinbase", "kraken"])
        rebalancer.set_rebalance_assets(["USD"])
        rebalancer.set_rebalancing_strategy_margin(50.0)
        
        # Create portfolio with uneven USD distribution
        portfolio = Portfolio(
            initial_balances={"binance": 900.0, "coinbase": 300.0, "kraken": 300.0},
            portfolio_currency="USD"
        )

        # Act
        transfers = rebalancer.update_rebalancing(portfolio)

        # Assert
        assert len(transfers) >= 1
        # Should have transfers from binance to other exchanges
        binance_transfers = [t for t in transfers if t.from_exchange == "binance"]
        assert len(binance_transfers) > 0

    def test_update_rebalancing_uniform_strategy_with_margin(self):
        """Test update_rebalancing with margin threshold."""
        # Arrange
        rebalancer = Rebalancer()
        rebalancer.set_rebalancing_strategy(RebalancingStrategy.UNIFORM)
        rebalancer.set_rebalance_exchanges(["binance", "coinbase"])
        rebalancer.set_rebalance_assets(["USD"])
        rebalancer.set_rebalancing_strategy_margin(200.0)  # High margin
        
        # Create portfolio with small imbalance (within margin threshold)
        portfolio = Portfolio(
            initial_balances={"binance": 600.0, "coinbase": 400.0},
            portfolio_currency="USD"
        )

        # Act
        transfers = rebalancer.update_rebalancing(portfolio)

        # Assert
        assert transfers == []  # No transfers due to margin threshold

    def test_update_rebalancing_uniform_strategy_multiple_assets(self):
        """Test update_rebalancing with multiple assets."""
        # Arrange
        rebalancer = Rebalancer()
        rebalancer.set_rebalancing_strategy(RebalancingStrategy.UNIFORM)
        rebalancer.set_rebalance_exchanges(["binance", "coinbase"])
        rebalancer.set_rebalance_assets(["USD", "BTC"])
        rebalancer.set_rebalancing_strategy_margin(50.0)
        
        # Create portfolio with USD balances and BTC positions
        portfolio = Portfolio(
            initial_balances={"binance": 800.0, "coinbase": 200.0},
            portfolio_currency="USD"
        )
        
        # Add BTC positions to create uneven distribution
        btc_binance = Position("binance", "BTC/USD", qty=1.5, price=50000.0)
        btc_coinbase = Position("coinbase", "BTC/USD", qty=0.5, price=50000.0)
        portfolio._open_positions["binance"]["BTC"] = btc_binance
        portfolio._open_positions["coinbase"]["BTC"] = btc_coinbase

        # Act
        transfers = rebalancer.update_rebalancing(portfolio)

        # Assert
        assert len(transfers) >= 2  # Should have transfers for both assets
        usd_transfers = [t for t in transfers if t.asset == "USD"]
        btc_transfers = [t for t in transfers if t.asset == "BTC"]
        assert len(usd_transfers) > 0
        assert len(btc_transfers) > 0

    def test_update_rebalancing_uniform_strategy_complex_scenario(self):
        """Test update_rebalancing with complex rebalancing scenario."""
        # Arrange
        rebalancer = Rebalancer()
        rebalancer.set_rebalancing_strategy(RebalancingStrategy.UNIFORM)
        rebalancer.set_rebalance_exchanges(["binance", "coinbase", "kraken"])
        rebalancer.set_rebalance_assets(["USD"])
        rebalancer.set_rebalancing_strategy_margin(100.0)
        
        # Create portfolio with very uneven USD distribution
        portfolio = Portfolio(
            initial_balances={"binance": 2000.0, "coinbase": 500.0, "kraken": 500.0},
            portfolio_currency="USD"
        )

        # Act
        transfers = rebalancer.update_rebalancing(portfolio)

        # Assert
        assert len(transfers) > 0
        # Should have multiple transfers to rebalance
        total_transferred = sum(t.qty for t in transfers)
        assert total_transferred > 0

    def test_update_rebalancing_uniform_strategy_exact_balance(self):
        """Test update_rebalancing when balances are exactly equal."""
        # Arrange
        rebalancer = Rebalancer()
        rebalancer.set_rebalancing_strategy(RebalancingStrategy.UNIFORM)
        rebalancer.set_rebalance_exchanges(["binance", "coinbase", "kraken"])
        rebalancer.set_rebalance_assets(["USD"])
        rebalancer.set_rebalancing_strategy_margin(0.0)
        
        # Create portfolio with perfectly balanced USD distribution
        portfolio = Portfolio(
            initial_balances={"binance": 500.0, "coinbase": 500.0, "kraken": 500.0},
            portfolio_currency="USD"
        )

        # Act
        transfers = rebalancer.update_rebalancing(portfolio)

        # Assert
        assert transfers == []  # No transfers needed

    def test_update_rebalancing_uniform_strategy_single_exchange(self):
        """Test update_rebalancing with single exchange (no rebalancing possible)."""
        # Arrange
        rebalancer = Rebalancer()
        rebalancer.set_rebalancing_strategy(RebalancingStrategy.UNIFORM)
        rebalancer.set_rebalance_exchanges(["binance"])
        rebalancer.set_rebalance_assets(["USD"])
        
        # Create portfolio with single exchange
        portfolio = Portfolio(
            initial_balances={"binance": 1000.0},
            portfolio_currency="USD"
        )

        # Act
        transfers = rebalancer.update_rebalancing(portfolio)

        # Assert
        assert transfers == []  # No rebalancing possible with single exchange
