"""Unit tests for the transfer module."""

import pytest
from unittest.mock import patch

from deepalpharesearch.trading.enums import OperationStatus, OperationType
from deepalpharesearch.trading.exceptions import TradingOperationError
from deepalpharesearch.trading.transfer import Transfer


class TestTransfer:
    """Test cases for Transfer class."""

    def test_transfer_initialization(self):
        """Test that Transfer initializes correctly."""
        # Arrange
        asset = "USD"
        from_exchange = "binance"
        to_exchange = "coinbase"
        qty = 1000.0
        creation_ts = 1234567890

        # Act
        transfer = Transfer(
            asset=asset,
            from_exchange=from_exchange,
            to_exchange=to_exchange,
            qty=qty,
            creation_ts=creation_ts
        )

        # Assert
        assert transfer.type == OperationType.TRANSFER
        assert transfer.asset == asset
        assert transfer.from_exchange == from_exchange
        assert transfer.to_exchange == to_exchange
        assert transfer.qty == qty
        assert transfer.creation_ts == creation_ts
        assert transfer.status == OperationStatus.PENDING
        assert len(transfer.id) == 32  # UUID hex string length

    def test_transfer_initialization_without_creation_ts(self):
        """Test that Transfer uses current time when creation_ts is None."""
        # Arrange
        asset = "BTC"
        from_exchange = "binance"
        to_exchange = "coinbase"
        qty = 0.5
        current_time = 1234567890

        # Act
        with patch('deepalpharesearch.trading.trading_operation.datetime') as mock_datetime:
            mock_datetime.now.return_value.timestamp.return_value = current_time
            transfer = Transfer(
                asset=asset,
                from_exchange=from_exchange,
                to_exchange=to_exchange,
                qty=qty
            )

        # Assert
        assert transfer.creation_ts == current_time
        assert transfer.status == OperationStatus.PENDING

    def test_transfer_inheritance_from_trading_operation(self):
        """Test that Transfer properly inherits from TradingOperation."""
        # Arrange
        transfer = Transfer(
            asset="USD",
            from_exchange="binance",
            to_exchange="coinbase",
            qty=1000.0
        )

        # Act
        transfer.submit()
        transfer.cancel()

        # Assert
        assert transfer.status == OperationStatus.CANCELED
        assert transfer.previous_status == OperationStatus.SUBMITTED

    def test_mark_as_completed_with_fee_and_timestamp(self):
        """Test marking a transfer as completed with fee and timestamp."""
        # Arrange
        transfer = Transfer(
            asset="USD",
            from_exchange="binance",
            to_exchange="coinbase",
            qty=1000.0
        )
        transfer.submit()
        fee = 5.0
        timestamp = 1234567890

        # Act
        transfer.mark_as_completed(fee=fee, timestamp=timestamp)

        # Assert
        assert transfer.status == OperationStatus.FILLED
        assert transfer.fee == fee
        assert transfer.termination_ts == timestamp

    def test_mark_as_completed_without_fee_and_timestamp(self):
        """Test marking a transfer as completed without fee and timestamp."""
        # Arrange
        transfer = Transfer(
            asset="BTC",
            from_exchange="binance",
            to_exchange="coinbase",
            qty=0.5
        )
        transfer.submit()
        current_time = 1234567890

        # Act
        with patch('deepalpharesearch.trading.trading_operation.datetime') as mock_datetime:
            mock_datetime.now.return_value.timestamp.return_value = current_time
            transfer.mark_as_completed()

        # Assert
        assert transfer.status == OperationStatus.FILLED
        assert transfer.fee is None
        assert transfer.termination_ts == current_time

    def test_mark_as_completed_with_fee_only(self):
        """Test marking a transfer as completed with fee only."""
        # Arrange
        transfer = Transfer(
            asset="ETH",
            from_exchange="coinbase",
            to_exchange="binance",
            qty=2.0
        )
        transfer.submit()
        fee = 0.01
        current_time = 1234567890

        # Act
        with patch('deepalpharesearch.trading.trading_operation.datetime') as mock_datetime:
            mock_datetime.now.return_value.timestamp.return_value = current_time
            transfer.mark_as_completed(fee=fee)

        # Assert
        assert transfer.status == OperationStatus.FILLED
        assert transfer.fee == fee
        assert transfer.termination_ts == current_time

    def test_mark_as_completed_invalid_status_raises_error(self):
        """Test that marking as completed from non-SUBMITTED status raises error."""
        # Arrange
        transfer = Transfer(
            asset="USD",
            from_exchange="binance",
            to_exchange="coinbase",
            qty=1000.0
        )
        # Transfer is in PENDING status, not SUBMITTED

        # Act & Assert
        with pytest.raises(TradingOperationError) as exc_info:
            transfer.mark_as_completed()
        
        assert "Cannot mark an operation as filled that is not in SUBMITTED status" in str(exc_info.value)

    def test_transfer_with_different_assets(self):
        """Test transfer creation with different assets."""
        # Arrange & Act
        usd_transfer = Transfer("USD", "binance", "coinbase", 1000.0)
        btc_transfer = Transfer("BTC", "coinbase", "binance", 0.5)
        eth_transfer = Transfer("ETH", "kraken", "binance", 2.0)

        # Assert
        assert usd_transfer.asset == "USD"
        assert btc_transfer.asset == "BTC"
        assert eth_transfer.asset == "ETH"

    def test_transfer_with_different_exchanges(self):
        """Test transfer creation with different exchange combinations."""
        # Arrange & Act
        transfer1 = Transfer("USD", "binance", "coinbase", 1000.0)
        transfer2 = Transfer("BTC", "coinbase", "kraken", 0.5)
        transfer3 = Transfer("ETH", "kraken", "binance", 2.0)

        # Assert
        assert transfer1.from_exchange == "binance" and transfer1.to_exchange == "coinbase"
        assert transfer2.from_exchange == "coinbase" and transfer2.to_exchange == "kraken"
        assert transfer3.from_exchange == "kraken" and transfer3.to_exchange == "binance"

    def test_transfer_with_different_quantities(self):
        """Test transfer creation with different quantities."""
        # Arrange & Act
        small_transfer = Transfer("USD", "binance", "coinbase", 10.0)
        large_transfer = Transfer("USD", "binance", "coinbase", 1000000.0)
        fractional_transfer = Transfer("BTC", "binance", "coinbase", 0.00000001)

        # Assert
        assert small_transfer.qty == 10.0
        assert large_transfer.qty == 1000000.0
        assert fractional_transfer.qty == 0.00000001

    def test_transfer_lifecycle(self):
        """Test complete transfer lifecycle from creation to completion."""
        # Arrange
        transfer = Transfer(
            asset="USD",
            from_exchange="binance",
            to_exchange="coinbase",
            qty=1000.0,
            creation_ts=1234567890
        )

        # Act & Assert - Initial state
        assert transfer.status == OperationStatus.PENDING
        assert transfer.previous_status is None
        assert transfer.termination_ts is None
        assert transfer.fee is None

        # Act & Assert - Submit
        transfer.submit()
        assert transfer.status == OperationStatus.SUBMITTED
        assert transfer.previous_status == OperationStatus.PENDING

        # Act & Assert - Complete
        transfer.mark_as_completed(fee=5.0, timestamp=1234567891)
        assert transfer.status == OperationStatus.FILLED
        assert transfer.previous_status == OperationStatus.SUBMITTED
        assert transfer.fee == 5.0
        assert transfer.termination_ts == 1234567891

    def test_transfer_cancel_lifecycle(self):
        """Test transfer cancellation lifecycle."""
        # Arrange
        transfer = Transfer(
            asset="BTC",
            from_exchange="binance",
            to_exchange="coinbase",
            qty=0.5
        )

        # Act & Assert - Submit then cancel
        transfer.submit()
        transfer.cancel(timestamp=1234567890)

        # Assert
        assert transfer.status == OperationStatus.CANCELED
        assert transfer.previous_status == OperationStatus.SUBMITTED
        assert transfer.termination_ts == 1234567890

    def test_transfer_cancel_from_pending(self):
        """Test transfer cancellation from pending status."""
        # Arrange
        transfer = Transfer(
            asset="ETH",
            from_exchange="coinbase",
            to_exchange="binance",
            qty=2.0
        )

        # Act
        transfer.cancel(timestamp=1234567890)

        # Assert
        assert transfer.status == OperationStatus.CANCELED
        assert transfer.previous_status == OperationStatus.PENDING
        assert transfer.termination_ts == 1234567890

    def test_transfer_unique_ids(self):
        """Test that different transfers have unique IDs."""
        # Arrange & Act
        transfer1 = Transfer("USD", "binance", "coinbase", 1000.0)
        transfer2 = Transfer("USD", "binance", "coinbase", 1000.0)
        transfer3 = Transfer("USD", "binance", "coinbase", 1000.0)

        # Assert
        assert transfer1.id != transfer2.id
        assert transfer2.id != transfer3.id
        assert transfer1.id != transfer3.id
        assert len(transfer1.id) == 32
        assert len(transfer2.id) == 32
        assert len(transfer3.id) == 32
