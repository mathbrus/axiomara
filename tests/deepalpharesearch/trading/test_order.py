import pytest
from deepalpharesearch.trading.order import Order
from deepalpharesearch.trading.enums import (
    OrderDirection,
    OrderStatus,
    OrderTIF,
    OrderType,
)
from deepalpharesearch.trading.exceptions import OrderError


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


def test_order_initialization(sample_order):
    """
    Test if order is initialized with correct attributes.
    """
    assert sample_order.pair == "BTC/USDT"
    assert sample_order.direction == OrderDirection.LONG
    assert sample_order.qty == 1.0
    assert sample_order.type == OrderType.LIMIT
    assert sample_order.time_in_force == OrderTIF.GTC
    assert sample_order.exchange == "binance"
    assert sample_order.order_price == 50000.0
    assert sample_order.filled_price is None
    assert sample_order.status == OrderStatus.PENDING
    assert sample_order.previous_status is None
    assert sample_order.debit_symbol == "BTC"
    assert sample_order.credit_symbol == "USDT"
    assert sample_order.fee is None


def test_order_submit(sample_order):
    """
    Test order submission.
    """
    sample_order.submit()
    assert sample_order.status == OrderStatus.SUBMITTED
    assert sample_order.previous_status == OrderStatus.PENDING


def test_order_cancel(sample_order):
    """
    Test order cancellation.
    """
    sample_order.submit()
    sample_order.cancel()
    assert sample_order.status == OrderStatus.CANCELED
    assert sample_order.previous_status == OrderStatus.SUBMITTED


def test_order_fill(sample_order):
    """
    Test order fill.
    """
    sample_order.submit()
    sample_order.mark_as_filled(filled_price=50001.0, fee=0.1)
    assert sample_order.status == OrderStatus.FILLED
    assert sample_order.previous_status == OrderStatus.SUBMITTED
    assert sample_order.filled_price == 50001.0
    assert sample_order.fee == 0.1


def test_order_expire(sample_order):
    """
    Test order expiration.
    """
    sample_order.submit()
    sample_order.mark_as_expired()
    assert sample_order.status == OrderStatus.EXPIRED
    assert sample_order.previous_status == OrderStatus.SUBMITTED


def test_order_fail(sample_order):
    """
    Test order failure.
    """
    sample_order.submit()
    sample_order.mark_as_failed()
    assert sample_order.status == OrderStatus.FAILED
    assert sample_order.previous_status == OrderStatus.SUBMITTED


def test_invalid_status_transitions(sample_order):
    """
    Test invalid order status transitions.
    """
    # Cannot cancel a filled order
    sample_order.submit()
    sample_order.mark_as_filled(filled_price=50001.0, fee=0.1)
    with pytest.raises(OrderError):
        sample_order.cancel()

    # Cannot submit an already submitted order
    new_order = sample_order = Order(
        pair="BTC/USDT",
        direction=OrderDirection.LONG,
        price=50000.0,
        qty=1.0,
        type=OrderType.LIMIT,
        time_in_force=OrderTIF.GTC,
        exchange="binance",
    )
    new_order.submit()
    with pytest.raises(OrderError):
        new_order.submit()
