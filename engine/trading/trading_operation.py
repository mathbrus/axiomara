import uuid
from abc import ABC
from datetime import datetime

from engine.trading.enums import OperationStatus
from engine.trading.exceptions import TradingOperationError


class TradingOperation(ABC):
    """Base class for trading operations (orders, transfers, etc.).

    This abstract base class provides common functionality for all trading
    operations including status management, lifecycle tracking, and basic
    operation handling. It enforces a consistent interface and behavior
    across different types of trading operations.

    Attributes
    ----------
        type: Which OperationType the class represents.
        id: Unique identifier for the operation.
        creation_ts: Timestamp when the operation was created.
        status: Current status of the operation.
        previous_status: Previous status of the operation.
        termination_ts: Timestamp when the operation was terminated.
        fee: Fee associated with the operation.
        exchange: Exchange name where the operation takes place.

    """

    type = None

    def __init__(
        self,
        qty: float,
        creation_ts: int = None,
    ):
        """Initialize a new trading operation.

        Args:
        ----
            qty: Quantity of the asset (or base asset in case of trading orders).
            creation_ts: Unix timestamp in milliseconds when the operation
                was created. If not provided, uses the current time.

        """
        self.id = uuid.uuid4().hex  # 32-character hexadecimal string
        self.creation_ts = (
            creation_ts
            if creation_ts is not None
            else int(datetime.now().timestamp() * 1000)
        )
        self.qty = qty

        self.status = OperationStatus.PENDING
        self.previous_status = None
        self.termination_ts = None
        self.fee = None

    def _change_status(self, new_status: OperationStatus) -> None:
        """Change the status of the operation.

        This method enforces valid status transitions for operations:
        - CANCELED: Only from SUBMITTED or PENDING
        - SUBMITTED: Only from PENDING
        - FILLED: Only from SUBMITTED

        Args:
        ----
            new_status: The new status to set.

        Raises:
        ------
            TradingOperationError: If the status change is not allowed based on the
                current status.

        """
        if new_status == OperationStatus.CANCELED and self.status not in [
            OperationStatus.SUBMITTED,
            OperationStatus.PENDING,
        ]:
            raise TradingOperationError(
                "Cannot cancel an operation that is not in SUBMITTED or PENDING status."
            )
        elif (
            new_status == OperationStatus.SUBMITTED
            and self.status != OperationStatus.PENDING
        ):
            raise TradingOperationError(
                "Cannot submit an operation that is not in PENDING status."
            )
        elif (
            new_status == OperationStatus.FILLED
            and self.status != OperationStatus.SUBMITTED
        ):
            raise TradingOperationError(
                "Cannot mark an operation as filled that is not in SUBMITTED status."
            )
        else:
            self.previous_status = self.status
            self.status = new_status

    def submit(self) -> None:
        """Submit the operation to the exchange.

        Changes the operation status from PENDING to SUBMITTED.
        This represents the operation being sent to the exchange.

        Raises
        ------
            TradingOperationError: If the operation is not in PENDING status.

        """
        self._change_status(OperationStatus.SUBMITTED)

    def cancel(self, timestamp: int = None) -> None:
        """Cancel the operation.

        Changes the operation status to CANCELED and records the termination time.

        Args:
        ----
            timestamp: Unix timestamp in milliseconds when the operation
                was cancelled. If not provided, uses the current time.

        Raises:
        ------
            TradingOperationError: If the operation is not in
                SUBMITTED or PENDING status.

        """
        self._change_status(OperationStatus.CANCELED)
        if timestamp:
            self.termination_ts = timestamp
        else:
            self.termination_ts = int(datetime.now().timestamp() * 1000)

    def mark_as_completed(self, fee: float = None, timestamp: int = None) -> None:
        """Mark the operation as completed.

        Updates the operation with its completion details and changes its status
        to FILLED. This is a generic implementation that can be overridden by
        subclasses for operation-specific completion logic.

        Args:
        ----
            fee: Fee associated with the operation.
            timestamp: Unix timestamp in milliseconds when the operation
                was completed. If not provided, uses the current time.

        Raises:
        ------
            TradingOperationError: If the operation is not in SUBMITTED status.

        """
        if fee is not None:
            self.fee = fee
        self._change_status(OperationStatus.FILLED)
        if timestamp:
            self.termination_ts = timestamp
        else:
            self.termination_ts = int(datetime.now().timestamp() * 1000)
