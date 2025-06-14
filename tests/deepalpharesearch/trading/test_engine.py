import pytest
from deepalpharesearch.trading.engine import TradingEngine
from deepalpharesearch.trading.order_book import Orderbook
from deepalpharesearch.trading.wallet import Wallet
from deepalpharesearch.trading.order import Order
from deepalpharesearch.trading.enums import OrderDirection, OrderTIF, OrderType


@pytest.fixture
def sample_wallet():
    exchanges = ["binance"]
    pairs = ["BTC/USDT", "ETH/USDT"]
    initial_balances = {"binance": {"BTC": 1.0, "ETH": 5.0, "USDT": 10000.0}}
    return Wallet(exchanges=exchanges, pairs=pairs, initial_balances=initial_balances)


@pytest.fixture
def empty_orderbook():
    return Orderbook()


@pytest.fixture
def trading_engine(sample_wallet, empty_orderbook):
    return TradingEngine(orderbook=empty_orderbook, wallet=sample_wallet)


@pytest.fixture
def valid_buy_order():
    """
    Order to buy 0.1 BTC at 50000 USDT (total 5000 USDT)
    """
    return Order(
        pair="BTC/USDT",
        direction=OrderDirection.LONG,
        price=50000.0,
        qty=0.1,
        type=OrderType.LIMIT,
        time_in_force=OrderTIF.GTC,
        exchange="binance",
    )


@pytest.fixture
def invalid_buy_order():
    """Order to buy 1 BTC at 50000 USDT (total 50000 USDT) - insufficient funds"""
    return Order(
        pair="BTC/USDT",
        direction=OrderDirection.LONG,
        price=50000.0,
        qty=1.0,
        type=OrderType.LIMIT,
        time_in_force=OrderTIF.GTC,
        exchange="binance",
    )


@pytest.fixture
def valid_sell_order():
    """
    Order to sell 0.5 BTC at 50000 USDT.
    """
    return Order(
        pair="BTC/USDT",
        direction=OrderDirection.SHORT,
        price=50000.0,
        qty=0.5,
        type=OrderType.LIMIT,
        time_in_force=OrderTIF.GTC,
        exchange="binance",
    )


@pytest.fixture
def invalid_sell_order():
    """Order to sell 2 BTC at 50000 USDT - insufficient BTC"""
    return Order(
        pair="BTC/USDT",
        direction=OrderDirection.SHORT,
        price=50000.0,
        qty=2.0,
        type=OrderType.LIMIT,
        time_in_force=OrderTIF.GTC,
        exchange="binance",
    )


def test_engine_initialization(trading_engine):
    """
    Test trading engine initialization.
    """
    assert trading_engine.filled_orders_counts == 0
    assert trading_engine.cancelled_orders_counts == 0
    assert isinstance(trading_engine.orderbook, Orderbook)
    assert isinstance(trading_engine.wallet, Wallet)


def test_has_sufficient_funding_valid_buy(trading_engine, valid_buy_order):
    """
    Test funding check for valid buy order.
    """
    assert trading_engine.has_sufficient_funding(valid_buy_order) is True


def test_has_sufficient_funding_invalid_buy(trading_engine, invalid_buy_order):
    """
    Test funding check for invalid buy order.
    """
    assert trading_engine.has_sufficient_funding(invalid_buy_order) is False


def test_has_sufficient_funding_valid_sell(trading_engine, valid_sell_order):
    """
    Test funding check for valid sell order.
    """
    assert trading_engine.has_sufficient_funding(valid_sell_order) is True


def test_has_sufficient_funding_invalid_sell(trading_engine, invalid_sell_order):
    """
    Test funding check for invalid sell order.
    """
    assert trading_engine.has_sufficient_funding(invalid_sell_order) is False


def test_execute_single_valid_order(trading_engine, valid_buy_order):
    """
    Test execution of a single valid order.
    """
    initial_btc = trading_engine.wallet.get_balance("binance", "BTC")
    initial_usdt = trading_engine.wallet.get_balance("binance", "USDT")

    trading_engine.orderbook.add_order(valid_buy_order)
    trading_engine.execute_and_clear_orderbook(timestamp=1234567890)

    # Check order execution
    assert trading_engine.filled_orders_counts == 1
    assert trading_engine.cancelled_orders_counts == 0

    # Check wallet balances
    assert (
        trading_engine.wallet.get_balance("binance", "BTC")
        == initial_btc + valid_buy_order.qty
    )
    assert trading_engine.wallet.get_balance("binance", "USDT") == initial_usdt - (
        valid_buy_order.qty * valid_buy_order.order_price
    )

    # Check orderbook is cleared
    assert len(trading_engine.orderbook.orders) == 0


def test_execute_single_invalid_order(trading_engine, invalid_buy_order):
    """
    Test execution of a single invalid order.
    """
    initial_btc = trading_engine.wallet.get_balance("binance", "BTC")
    initial_usdt = trading_engine.wallet.get_balance("binance", "USDT")

    trading_engine.orderbook.add_order(invalid_buy_order)
    trading_engine.execute_and_clear_orderbook(timestamp=1234567890)

    # Check order cancellation
    assert trading_engine.filled_orders_counts == 0
    assert trading_engine.cancelled_orders_counts == 1

    # Check wallet balances unchanged
    assert trading_engine.wallet.get_balance("binance", "BTC") == initial_btc
    assert trading_engine.wallet.get_balance("binance", "USDT") == initial_usdt

    # Check orderbook is cleared
    assert len(trading_engine.orderbook.orders) == 0


def test_execute_multiple_mixed_orders(
    trading_engine, valid_buy_order, invalid_buy_order, valid_sell_order
):
    """
    Test execution of multiple orders with mixed validity.
    """
    trading_engine.orderbook.add_order(valid_buy_order)
    trading_engine.orderbook.add_order(invalid_buy_order)
    trading_engine.orderbook.add_order(valid_sell_order)

    trading_engine.execute_and_clear_orderbook(timestamp=1234567890)

    # Check execution counts
    assert trading_engine.filled_orders_counts == 2  # valid buy and valid sell
    assert trading_engine.cancelled_orders_counts == 1  # invalid buy

    # Check orderbook is cleared
    assert len(trading_engine.orderbook.orders) == 0


def test_trading_engine_summary(trading_engine, valid_buy_order, invalid_buy_order):
    """
    Test trading engine summary.
    """
    trading_engine.orderbook.add_order(valid_buy_order)
    trading_engine.orderbook.add_order(invalid_buy_order)

    trading_engine.execute_and_clear_orderbook(timestamp=1234567890)

    summary = trading_engine.summary()
    assert summary["filled_orders"] == 1
    assert summary["cancelled_orders"] == 1
