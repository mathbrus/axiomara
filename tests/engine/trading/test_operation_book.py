"""Unit tests for the operation book module."""

import pytest

from deepalpharesearch.trading.enums import OrderSide, TradingFeeType
from deepalpharesearch.trading.operation_book import OperationBook
from deepalpharesearch.trading.order import Order
from deepalpharesearch.trading.trading_operation import TradingOperation


class ConcreteTradingOperation(TradingOperation):
    """Concrete implementation of TradingOperation for testing."""

    def __init__(self, qty: float, creation_ts: int = None):
        super().__init__(qty=qty, creation_ts=creation_ts)


class TestOperationBook:
    """Test cases for OperationBook class."""

    def test_operation_book_initialization(self):
        """Test that OperationBook initializes correctly."""
        # Act
        book = OperationBook()

        # Assert
        assert len(book.pending_operations) == 0
        assert len(book.submitted_operations) == 0
        assert len(book.filled_operations) == 0
        assert len(book.canceled_operations) == 0

    def test_add_operation(self):
        """Test adding an operation to the book."""
        # Arrange
        book = OperationBook()
        operation = ConcreteTradingOperation(qty=100.0)

        # Act
        book.add_operation(operation)

        # Assert
        assert len(book.pending_operations) == 1
        assert book.pending_operations[0] == operation
        assert operation.id in book._pending_operations

    def test_add_multiple_operations(self):
        """Test adding multiple operations to the book."""
        # Arrange
        book = OperationBook()
        operation1 = ConcreteTradingOperation(qty=100.0)
        operation2 = ConcreteTradingOperation(qty=200.0)
        operation3 = ConcreteTradingOperation(qty=300.0)

        # Act
        book.add_operation(operation1)
        book.add_operation(operation2)
        book.add_operation(operation3)

        # Assert
        assert len(book.pending_operations) == 3
        assert operation1 in book.pending_operations
        assert operation2 in book.pending_operations
        assert operation3 in book.pending_operations

    def test_update_operation_pending_to_submitted(self):
        """Test updating operation status from PENDING to SUBMITTED."""
        # Arrange
        book = OperationBook()
        operation = ConcreteTradingOperation(qty=100.0)
        book.add_operation(operation)
        operation.submit()  # Changes status to SUBMITTED

        # Act
        book.update_operation(operation)

        # Assert
        assert len(book.pending_operations) == 0
        assert len(book.submitted_operations) == 1
        assert book.submitted_operations[0] == operation

    def test_update_operation_submitted_to_filled(self):
        """Test updating operation status from SUBMITTED to FILLED."""
        # Arrange
        book = OperationBook()
        operation = ConcreteTradingOperation(qty=100.0)
        book.add_operation(operation)
        operation.submit()
        book.update_operation(operation)
        operation.mark_as_completed(fee=5.0)

        # Act
        book.update_operation(operation)

        # Assert
        assert len(book.submitted_operations) == 0
        assert len(book.filled_operations) == 1
        assert book.filled_operations[0] == operation

    def test_update_operation_submitted_to_canceled(self):
        """Test updating operation status from SUBMITTED to CANCELED."""
        # Arrange
        book = OperationBook()
        operation = ConcreteTradingOperation(qty=100.0)
        book.add_operation(operation)
        operation.submit()
        book.update_operation(operation)
        operation.cancel()

        # Act
        book.update_operation(operation)

        # Assert
        assert len(book.submitted_operations) == 0
        assert len(book.canceled_operations) == 1
        assert book.canceled_operations[0] == operation

    def test_update_operation_pending_to_canceled(self):
        """Test updating operation status from PENDING to CANCELED."""
        # Arrange
        book = OperationBook()
        operation = ConcreteTradingOperation(qty=100.0)
        book.add_operation(operation)
        operation.cancel()

        # Act
        book.update_operation(operation)

        # Assert
        assert len(book.pending_operations) == 0
        assert len(book.canceled_operations) == 1
        assert book.canceled_operations[0] == operation

    def test_pending_operations_property(self):
        """Test the pending_operations property."""
        # Arrange
        book = OperationBook()
        operation1 = ConcreteTradingOperation(qty=100.0)
        operation2 = ConcreteTradingOperation(qty=200.0)
        book.add_operation(operation1)
        book.add_operation(operation2)

        # Act
        pending_ops = book.pending_operations

        # Assert
        assert len(pending_ops) == 2
        assert operation1 in pending_ops
        assert operation2 in pending_ops
        assert isinstance(pending_ops, list)

    def test_submitted_operations_property(self):
        """Test the submitted_operations property."""
        # Arrange
        book = OperationBook()
        operation = ConcreteTradingOperation(qty=100.0)
        book.add_operation(operation)
        operation.submit()
        book.update_operation(operation)

        # Act
        submitted_ops = book.submitted_operations

        # Assert
        assert len(submitted_ops) == 1
        assert operation in submitted_ops
        assert isinstance(submitted_ops, list)

    def test_filled_operations_property(self):
        """Test the filled_operations property."""
        # Arrange
        book = OperationBook()
        operation = ConcreteTradingOperation(qty=100.0)
        book.add_operation(operation)
        operation.submit()
        book.update_operation(operation)
        operation.mark_as_completed(fee=5.0)
        book.update_operation(operation)

        # Act
        filled_ops = book.filled_operations

        # Assert
        assert len(filled_ops) == 1
        assert operation in filled_ops
        assert isinstance(filled_ops, list)

    def test_canceled_operations_property(self):
        """Test the canceled_operations property."""
        # Arrange
        book = OperationBook()
        operation = ConcreteTradingOperation(qty=100.0)
        book.add_operation(operation)
        operation.cancel()
        book.update_operation(operation)

        # Act
        canceled_ops = book.canceled_operations

        # Assert
        assert len(canceled_ops) == 1
        assert operation in canceled_ops
        assert isinstance(canceled_ops, list)

    def test_operation_book_with_multiple_statuses(self):
        """Test operation book with operations in different statuses."""
        # Arrange
        book = OperationBook()

        # Create operations in different states
        pending_op = ConcreteTradingOperation(qty=100.0)
        submitted_op = ConcreteTradingOperation(qty=200.0)
        filled_op = ConcreteTradingOperation(qty=300.0)
        canceled_op = ConcreteTradingOperation(qty=400.0)

        # Add and update operations to different states
        book.add_operation(pending_op)

        book.add_operation(submitted_op)
        submitted_op.submit()
        book.update_operation(submitted_op)

        book.add_operation(filled_op)
        filled_op.submit()
        book.update_operation(filled_op)
        filled_op.mark_as_completed(fee=10.0)
        book.update_operation(filled_op)

        book.add_operation(canceled_op)
        canceled_op.cancel()
        book.update_operation(canceled_op)

        # Act & Assert
        assert len(book.pending_operations) == 1
        assert len(book.submitted_operations) == 1
        assert len(book.filled_operations) == 1
        assert len(book.canceled_operations) == 1

        assert pending_op in book.pending_operations
        assert submitted_op in book.submitted_operations
        assert filled_op in book.filled_operations
        assert canceled_op in book.canceled_operations

    def test_operation_book_operations_are_stored_by_id(self):
        """Test that operations are stored using their ID as the key."""
        # Arrange
        book = OperationBook()
        operation = ConcreteTradingOperation(qty=100.0)
        operation_id = operation.id

        # Act
        book.add_operation(operation)

        # Assert
        assert operation_id in book._pending_operations
        assert book._pending_operations[operation_id] == operation

    def test_update_operation_removes_from_previous_status(self):
        """Test that update_operation removes operation from previous status collection."""
        # Arrange
        book = OperationBook()
        operation = ConcreteTradingOperation(qty=100.0)
        book.add_operation(operation)
        operation.submit()

        # Act
        book.update_operation(operation)

        # Assert
        assert operation.id not in book._pending_operations
        assert operation.id in book._submitted_operations

    def test_change_fee_type_successful(self):
        """Test successfully changing trading fee type."""
        # Arrange
        book = OperationBook()
        order = Order(
            pair="BTC/USD",
            side=OrderSide.BUY,
            qty=1.0,
            exchange="binance",
            trading_fee_type=TradingFeeType.TAKER,
        )
        book.add_operation(order)
        order.submit()
        book.update_operation(order)

        # Act
        book.change_trading_fee_type(order.id, TradingFeeType.MAKER)

        # Assert
        assert order.trading_fee_type == TradingFeeType.MAKER
        assert (
            book._submitted_operations[order.id].trading_fee_type
            == TradingFeeType.MAKER
        )

    def test_change_fee_type_invalid_fee_type(self):
        """Test error handling for invalid trading fee type."""
        # Arrange
        book = OperationBook()
        order = Order(pair="BTC/USD", side=OrderSide.BUY, qty=1.0, exchange="binance")
        book.add_operation(order)
        order.submit()
        book.update_operation(order)

        # Act & Assert
        with pytest.raises(ValueError, match="Invalid trading fee type"):
            book.change_trading_fee_type(order.id, "invalid_fee_type")

    def test_change_fee_type_operation_without_fee_type_attribute(self):
        """Test error handling for operation without trading_fee_type attribute."""
        # Arrange
        book = OperationBook()
        operation = ConcreteTradingOperation(qty=100.0)
        book.add_operation(operation)
        operation.submit()
        book.update_operation(operation)

        # Act & Assert
        with pytest.raises(
            ValueError, match="Operation has no trading_fee_type attribute"
        ):
            book.change_trading_fee_type(operation.id, TradingFeeType.MAKER)

    def test_change_fee_type_only_works_on_submitted_operations(self):
        """Test that change_trading_fee_type only works on submitted operations."""
        # Arrange
        book = OperationBook()
        order = Order(pair="BTC/USD", side=OrderSide.BUY, qty=1.0, exchange="binance")
        book.add_operation(order)  # Order is still pending

        # Act & Assert
        with pytest.raises(KeyError):
            book.change_trading_fee_type(order.id, TradingFeeType.MAKER)

    def test_change_fee_type_multiple_operations(self):
        """Test changing trading fee type for multiple operations."""
        # Arrange
        book = OperationBook()

        order1 = Order(
            pair="BTC/USD",
            side=OrderSide.BUY,
            qty=1.0,
            exchange="binance",
            trading_fee_type=TradingFeeType.TAKER,
        )
        order2 = Order(
            pair="ETH/USD",
            side=OrderSide.SELL,
            qty=2.0,
            exchange="coinbase",
            trading_fee_type=TradingFeeType.MAKER,
        )

        book.add_operation(order1)
        book.add_operation(order2)
        order1.submit()
        order2.submit()
        book.update_operation(order1)
        book.update_operation(order2)

        # Act
        book.change_trading_fee_type(order1.id, TradingFeeType.MAKER)
        book.change_trading_fee_type(order2.id, TradingFeeType.TAKER)

        # Assert
        assert order1.trading_fee_type == TradingFeeType.MAKER
        assert order2.trading_fee_type == TradingFeeType.TAKER
        assert (
            book._submitted_operations[order1.id].trading_fee_type
            == TradingFeeType.MAKER
        )
        assert (
            book._submitted_operations[order2.id].trading_fee_type
            == TradingFeeType.TAKER
        )
