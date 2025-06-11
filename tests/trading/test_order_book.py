import pytest
from deepalpharesearch.trading.order_book import Orderbook
from deepalpharesearch.trading.order import Order
from deepalpharesearch.trading.enums import OrderDirection, OrderTIF, OrderType


@pytest.fixture
def empty_orderbook():
    return Orderbook()


@pytest.fixture
def sample_order():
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
def sample_order_2():
    return Order(
        pair="ETH/USDT",
        direction=OrderDirection.SHORT,
        price=3000.0,
        qty=2.0,
        type=OrderType.LIMIT,
        time_in_force=OrderTIF.GTC,
        exchange="binance",
    )


def test_orderbook_initialization(empty_orderbook):
    """
    Test if orderbook is initialized with empty dictionaries.
    """
    assert empty_orderbook.orders == {}
    assert empty_orderbook.orders_archive == {}


def test_add_order(empty_orderbook, sample_order):
    """
    Test adding an order to the orderbook.
    """
    empty_orderbook.add_order(sample_order)
    assert len(empty_orderbook.orders) == 1
    assert empty_orderbook.orders[sample_order.order_id] == sample_order


def test_add_multiple_orders(empty_orderbook, sample_order, sample_order_2):
    """
    Test adding multiple orders to the orderbook.
    """
    empty_orderbook.add_order(sample_order)
    empty_orderbook.add_order(sample_order_2)
    assert len(empty_orderbook.orders) == 2
    assert empty_orderbook.orders[sample_order.order_id] == sample_order
    assert empty_orderbook.orders[sample_order_2.order_id] == sample_order_2


def test_remove_order(empty_orderbook, sample_order):
    """
    Test removing an order from the orderbook.
    """
    empty_orderbook.add_order(sample_order)
    assert len(empty_orderbook.orders) == 1

    empty_orderbook.remove_order(sample_order.order_id)
    assert len(empty_orderbook.orders) == 0


def test_get_order(empty_orderbook, sample_order):
    """
    Test getting an order from the orderbook.
    """
    empty_orderbook.add_order(sample_order)
    retrieved_order = empty_orderbook.get_order(sample_order.order_id)
    assert retrieved_order == sample_order


def test_list_orders(empty_orderbook, sample_order, sample_order_2):
    """
    Test listing all orders in the orderbook.
    """
    empty_orderbook.add_order(sample_order)
    empty_orderbook.add_order(sample_order_2)

    orders = empty_orderbook.list_orders()
    assert len(orders) == 2
    assert orders[sample_order.order_id] == sample_order
    assert orders[sample_order_2.order_id] == sample_order_2


def test_clear_orderbook(empty_orderbook, sample_order, sample_order_2):
    """
    Test clearing the orderbook and checking if orders are archived.
    """
    empty_orderbook.add_order(sample_order)
    empty_orderbook.add_order(sample_order_2)

    assert len(empty_orderbook.orders) == 2
    assert len(empty_orderbook.orders_archive) == 0

    empty_orderbook.clear()

    assert len(empty_orderbook.orders) == 0
    assert len(empty_orderbook.orders_archive) == 2
    assert empty_orderbook.orders_archive[sample_order.order_id] == sample_order
    assert empty_orderbook.orders_archive[sample_order_2.order_id] == sample_order_2


def test_get_nonexistent_order(empty_orderbook):
    """
    Test getting an order that doesn't exist.
    """
    with pytest.raises(KeyError):
        empty_orderbook.get_order("nonexistent_id")


def test_remove_nonexistent_order(empty_orderbook):
    """
    Test removing an order that doesn't exist.
    """
    with pytest.raises(KeyError):
        empty_orderbook.remove_order("nonexistent_id")
