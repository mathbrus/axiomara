import pytest
from deepalpharesearch.trading.wallet import Wallet
from deepalpharesearch.trading.order import Order
from deepalpharesearch.trading.enums import OrderDirection, OrderTIF, OrderType

@pytest.fixture
def sample_wallet():
    exchanges = ["binance", "kraken"]
    pairs = ["BTC/USDT", "ETH/USDT"]
    initial_balances = {
        "binance": {
            "BTC": 1.0,
            "ETH": 5.0,
            "USDT": 10000.0
        },
        "kraken": {
            "BTC": 0.5,
            "ETH": 2.0,
            "USDT": 5000.0
        }
    }
    return Wallet(exchanges=exchanges, pairs=pairs, initial_balances=initial_balances)

@pytest.fixture
def empty_wallet():
    exchanges = ["binance", "kraken"]
    pairs = ["BTC/USDT", "ETH/USDT"]
    initial_balances = {}
    return Wallet(exchanges=exchanges, pairs=pairs, initial_balances=initial_balances)

@pytest.fixture
def long_order():
    return Order(
        pair="BTC/USDT",
        direction=OrderDirection.LONG,
        price=50000.0,
        qty=0.1,
        type=OrderType.LIMIT,
        time_in_force=OrderTIF.GTC,
        exchange="binance"
    )

@pytest.fixture
def short_order():
    return Order(
        pair="ETH/USDT",
        direction=OrderDirection.SHORT,
        price=3000.0,
        qty=2.0,
        type=OrderType.LIMIT,
        time_in_force=OrderTIF.GTC,
        exchange="binance"
    )

def test_wallet_initialization(sample_wallet, empty_wallet):
    """Test wallet initialization with and without initial balances"""
    # Test sample wallet with initial balances
    assert sample_wallet.get_balance("binance", "BTC") == 1.0
    assert sample_wallet.get_balance("binance", "ETH") == 5.0
    assert sample_wallet.get_balance("binance", "USDT") == 10000.0
    assert sample_wallet.get_balance("kraken", "BTC") == 0.5
    assert sample_wallet.get_balance("kraken", "ETH") == 2.0
    assert sample_wallet.get_balance("kraken", "USDT") == 5000.0

    # Test empty wallet initialization
    assert empty_wallet.get_balance("binance", "BTC") == 0.0
    assert empty_wallet.get_balance("binance", "ETH") == 0.0
    assert empty_wallet.get_balance("binance", "USDT") == 0.0
    assert empty_wallet.get_balance("kraken", "BTC") == 0.0
    assert empty_wallet.get_balance("kraken", "ETH") == 0.0
    assert empty_wallet.get_balance("kraken", "USDT") == 0.0

def test_account_for_long_order(sample_wallet, long_order):
    """Test accounting for a long order"""
    initial_btc = sample_wallet.get_balance("binance", "BTC")
    initial_usdt = sample_wallet.get_balance("binance", "USDT")

    long_order.submit()
    long_order.mark_as_filled(long_order.order_price, fee=0.0)
    
    sample_wallet.account_for_filled_order(long_order)
    
    # Check that BTC increased and USDT decreased appropriately
    assert sample_wallet.get_balance("binance", "BTC") == initial_btc + long_order.qty
    assert sample_wallet.get_balance("binance", "USDT") == initial_usdt - (long_order.qty * long_order.order_price)

def test_account_for_short_order(sample_wallet, short_order):
    """Test accounting for a short order"""
    initial_eth = sample_wallet.get_balance("binance", "ETH")
    initial_usdt = sample_wallet.get_balance("binance", "USDT")
    
    short_order.submit()
    short_order.mark_as_filled(short_order.order_price, fee=0.0)
    
    sample_wallet.account_for_filled_order(short_order)
    
    # Check that ETH decreased and USDT increased appropriately
    assert sample_wallet.get_balance("binance", "ETH") == initial_eth - short_order.qty
    assert sample_wallet.get_balance("binance", "USDT") == initial_usdt + (short_order.qty * short_order.order_price)

def test_get_total_value(sample_wallet):
    """Test calculating total wallet value"""
    market_prices = {
        "BTC": 50000.0,
        "ETH": 3000.0,
        "USDT": 1.0
    }
    
    expected_value = (
        # Binance values
        (1.0 * 50000.0) +  # BTC
        (5.0 * 3000.0) +   # ETH
        (10000.0 * 1.0) +  # USDT
        # Kraken values
        (0.5 * 50000.0) +  # BTC
        (2.0 * 3000.0) +   # ETH
        (5000.0 * 1.0)     # USDT
    )
    
    total_value = sample_wallet.get_total_value(market_prices)
    assert total_value == expected_value

def test_get_total_value_missing_price(sample_wallet):
    """Test total value calculation with missing price"""
    market_prices = {
        "BTC": 50000.0,
        "USDT": 1.0
        # ETH price missing
    }
    
    with pytest.raises(ValueError, match="Symbol ETH not found in market prices"):
        sample_wallet.get_total_value(market_prices)

def test_get_balance_nonexistent_exchange(sample_wallet):
    """Test getting balance for nonexistent exchange"""
    with pytest.raises(KeyError):
        sample_wallet.get_balance("nonexistent_exchange", "BTC")

def test_get_balance_nonexistent_symbol(sample_wallet):
    """Test getting balance for nonexistent symbol"""
    with pytest.raises(KeyError):
        sample_wallet.get_balance("binance", "DOGEXX") 