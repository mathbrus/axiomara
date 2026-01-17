from deepalpharesearch.trading.enums import OperationType
from deepalpharesearch.trading.trading_operation import TradingOperation


class Transfer(TradingOperation):
    """Represents a transfer operation between exchanges.

    This class handles the transfer of funds between exchanges. It inherits
    common functionality from TradingOperation and adds transfer-specific
    attributes and methods for managing inter-exchange fund movements.

    Attributes
    ----------
        type: The operation type, always set to OperationType.TRANSFER.
        asset: The asset to transfer between exchanges.
        from_exchange: The source exchange for the transfer.
        to_exchange: The destination exchange for the transfer.
        qty: The quantity of the asset to transfer.
        id: Unique identifier for the transfer operation.
        creation_ts: Timestamp when the transfer was created.
        status: Current status of the transfer in its lifecycle.
        previous_status: Previous status of the transfer.
        fee: The fee associated with the transfer operation.
        termination_ts: Timestamp when the transfer was completed or canceled.

    """

    type = OperationType.TRANSFER

    def __init__(
        self,
        asset: str,
        from_exchange: str,
        to_exchange: str,
        qty: float,
        creation_ts: int = None,
    ):
        """Initialize the transfer.

        Args:
        ----
            asset: The asset to transfer.
            from_exchange: The exchange to transfer from.
            to_exchange: The exchange to transfer to.
            qty: The quantity to transfer.
            creation_ts: Timestamp when the transfer was created.
                If not provided, uses the current time.

        """
        # Initialize parent class with amount as qty and creation_ts
        super().__init__(qty=qty, creation_ts=creation_ts)

        # Transfer-specific attributes
        self.asset = asset
        self.from_exchange = from_exchange
        self.to_exchange = to_exchange

    def mark_as_completed(self, fee: float = None, timestamp: int = None) -> None:
        """Mark the transfer as completed.

        Updates the transfer with its completion details and changes its status
        to FILLED.

        Args:
        ----
            fee: Transfer fee.
            timestamp: Unix timestamp when the transfer was completed.
                If not provided, uses the current time.

        Raises:
        ------
            TradingOperationError: If the transfer is not in SUBMITTED status.

        """
        # Call parent's mark_as_completed method
        super().mark_as_completed(fee=fee, timestamp=timestamp)
