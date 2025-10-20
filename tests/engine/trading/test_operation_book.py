"""Unit tests for the operation book module."""
from deepalpharesearch.trading.operation_book import OperationBook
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
