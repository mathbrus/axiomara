"""Unit tests for the trading operation module."""

import pytest
from datetime import datetime
from unittest.mock import patch

from engine.trading.enums import OperationStatus
from engine.trading.exceptions import TradingOperationError
from engine.trading.trading_operation import TradingOperation


class ConcreteTradingOperation(TradingOperation):
    """Concrete implementation of TradingOperation for testing."""

    def __init__(self, qty: float, creation_ts: int = None):
        super().__init__(qty=qty, creation_ts=creation_ts)


class TestTradingOperation:
    """Test cases for TradingOperation base class."""

    def test_trading_operation_initialization(self):
        """Test that TradingOperation initializes correctly."""
        # Arrange
        qty = 100.0
        creation_ts = 1234567890

        # Act
        operation = ConcreteTradingOperation(qty=qty, creation_ts=creation_ts)

        # Assert
        assert operation.qty == qty
        assert operation.creation_ts == creation_ts
        assert operation.status == OperationStatus.PENDING
        assert operation.previous_status is None
        assert operation.termination_ts is None
        assert operation.fee is None
        assert len(operation.id) == 32  # UUID hex string length

    def test_trading_operation_initialization_with_current_time(self):
        """Test that TradingOperation uses current time when creation_ts is None."""
        # Arrange
        qty = 50.0
        current_time = int(datetime.now().timestamp())

        # Act
        with patch("engine.trading.trading_operation.datetime") as mock_datetime:
            mock_datetime.now.return_value.timestamp.return_value = current_time
            operation = ConcreteTradingOperation(qty=qty)

        # Assert (default timestamps are in milliseconds)
        assert operation.qty == qty
        assert operation.creation_ts == current_time * 1000
        assert operation.status == OperationStatus.PENDING

    def test_change_status_valid_transitions(self):
        """Test valid status transitions."""
        # Arrange
        operation = ConcreteTradingOperation(qty=100.0)

        # Act & Assert - PENDING to SUBMITTED
        operation._change_status(OperationStatus.SUBMITTED)
        assert operation.status == OperationStatus.SUBMITTED
        assert operation.previous_status == OperationStatus.PENDING

        # Act & Assert - SUBMITTED to FILLED
        operation._change_status(OperationStatus.FILLED)
        assert operation.status == OperationStatus.FILLED
        assert operation.previous_status == OperationStatus.SUBMITTED

    def test_change_status_cancel_from_pending(self):
        """Test canceling from PENDING status."""
        # Arrange
        operation = ConcreteTradingOperation(qty=100.0)

        # Act
        operation._change_status(OperationStatus.CANCELED)

        # Assert
        assert operation.status == OperationStatus.CANCELED
        assert operation.previous_status == OperationStatus.PENDING

    def test_change_status_cancel_from_submitted(self):
        """Test canceling from SUBMITTED status."""
        # Arrange
        operation = ConcreteTradingOperation(qty=100.0)
        operation._change_status(OperationStatus.SUBMITTED)

        # Act
        operation._change_status(OperationStatus.CANCELED)

        # Assert
        assert operation.status == OperationStatus.CANCELED
        assert operation.previous_status == OperationStatus.SUBMITTED

    def test_change_status_invalid_transitions(self):
        """Test invalid status transitions raise TradingOperationError."""
        # Arrange
        operation = ConcreteTradingOperation(qty=100.0)

        # Act & Assert - Cannot cancel from FILLED
        operation._change_status(OperationStatus.SUBMITTED)
        operation._change_status(OperationStatus.FILLED)

        with pytest.raises(TradingOperationError) as exc_info:
            operation._change_status(OperationStatus.CANCELED)

        assert (
            "Cannot cancel an operation that is not in SUBMITTED or PENDING status"
            in str(exc_info.value)
        )

    def test_change_status_invalid_submit_transition(self):
        """Test that submitting from non-PENDING status raises error."""
        # Arrange
        operation = ConcreteTradingOperation(qty=100.0)
        operation._change_status(OperationStatus.SUBMITTED)

        # Act & Assert
        with pytest.raises(TradingOperationError) as exc_info:
            operation._change_status(OperationStatus.SUBMITTED)

        assert "Cannot submit an operation that is not in PENDING status" in str(
            exc_info.value
        )

    def test_change_status_invalid_filled_transition(self):
        """Test that marking as filled from non-SUBMITTED status raises error."""
        # Arrange
        operation = ConcreteTradingOperation(qty=100.0)

        # Act & Assert
        with pytest.raises(TradingOperationError) as exc_info:
            operation._change_status(OperationStatus.FILLED)

        assert (
            "Cannot mark an operation as filled that is not in SUBMITTED status"
            in str(exc_info.value)
        )

    def test_submit_method(self):
        """Test the submit method."""
        # Arrange
        operation = ConcreteTradingOperation(qty=100.0)

        # Act
        operation.submit()

        # Assert
        assert operation.status == OperationStatus.SUBMITTED
        assert operation.previous_status == OperationStatus.PENDING

    def test_cancel_method_with_timestamp(self):
        """Test the cancel method with provided timestamp."""
        # Arrange
        operation = ConcreteTradingOperation(qty=100.0)
        timestamp = 1234567890

        # Act
        operation.cancel(timestamp=timestamp)

        # Assert
        assert operation.status == OperationStatus.CANCELED
        assert operation.termination_ts == timestamp

    def test_cancel_method_without_timestamp(self):
        """Test the cancel method without timestamp (uses current time)."""
        # Arrange
        operation = ConcreteTradingOperation(qty=100.0)
        current_time = int(datetime.now().timestamp())

        # Act
        with patch("engine.trading.trading_operation.datetime") as mock_datetime:
            mock_datetime.now.return_value.timestamp.return_value = current_time
            operation.cancel()

        # Assert (default timestamps are in milliseconds)
        assert operation.status == OperationStatus.CANCELED
        assert operation.termination_ts == current_time * 1000

    def test_mark_as_completed_with_fee_and_timestamp(self):
        """Test mark_as_completed with fee and timestamp."""
        # Arrange
        operation = ConcreteTradingOperation(qty=100.0)
        operation.submit()
        fee = 5.0
        timestamp = 1234567890

        # Act
        operation.mark_as_completed(fee=fee, timestamp=timestamp)

        # Assert
        assert operation.status == OperationStatus.FILLED
        assert operation.fee == fee
        assert operation.termination_ts == timestamp

    def test_mark_as_completed_without_fee_and_timestamp(self):
        """Test mark_as_completed without fee and timestamp."""
        # Arrange
        operation = ConcreteTradingOperation(qty=100.0)
        operation.submit()
        current_time = int(datetime.now().timestamp())

        # Act
        with patch("engine.trading.trading_operation.datetime") as mock_datetime:
            mock_datetime.now.return_value.timestamp.return_value = current_time
            operation.mark_as_completed()

        # Assert (default timestamps are in milliseconds)
        assert operation.status == OperationStatus.FILLED
        assert operation.fee is None
        assert operation.termination_ts == current_time * 1000

    def test_mark_as_completed_with_fee_only(self):
        """Test mark_as_completed with fee only."""
        # Arrange
        operation = ConcreteTradingOperation(qty=100.0)
        operation.submit()
        fee = 3.0
        current_time = int(datetime.now().timestamp())

        # Act
        with patch("engine.trading.trading_operation.datetime") as mock_datetime:
            mock_datetime.now.return_value.timestamp.return_value = current_time
            operation.mark_as_completed(fee=fee)

        # Assert (default timestamps are in milliseconds)
        assert operation.status == OperationStatus.FILLED
        assert operation.fee == fee
        assert operation.termination_ts == current_time * 1000

    def test_mark_as_completed_invalid_status(self):
        """Test that mark_as_completed from non-SUBMITTED status raises error."""
        # Arrange
        operation = ConcreteTradingOperation(qty=100.0)

        # Act & Assert
        with pytest.raises(TradingOperationError) as exc_info:
            operation.mark_as_completed()

        assert (
            "Cannot mark an operation as filled that is not in SUBMITTED status"
            in str(exc_info.value)
        )
