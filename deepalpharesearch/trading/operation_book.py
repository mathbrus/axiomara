from typing import Dict

from deepalpharesearch.trading.enums import OperationStatus, TradingFeeType
from deepalpharesearch.trading.trading_operation import TradingOperation


class OperationBook:
    """Maintains a collection of operations (orders, transfers) in various states.

    This class manages trading operations throughout their lifecycle, organizing
    them by status (pending, submitted, filled, canceled) and providing methods
    for operation management and retrieval.

    """

    def __init__(self) -> None:
        """Initialize an empty operations book."""
        self._pending_operations: Dict[str, TradingOperation] = {}
        self._submitted_operations: Dict[str, TradingOperation] = {}
        self._filled_operations: Dict[str, TradingOperation] = {}
        self._canceled_operations: Dict[str, TradingOperation] = {}

        self._MAPPING = {
            OperationStatus.PENDING: self._pending_operations,
            OperationStatus.SUBMITTED: self._submitted_operations,
            OperationStatus.FILLED: self._filled_operations,
            OperationStatus.CANCELED: self._canceled_operations,
        }

    def add_operation(self, operation: TradingOperation) -> None:
        """Add a pending operation to the operations book.

        Args:
        ----
            operation: The operation to add to the book.

        Note:
        ----
            The operation is stored using its id as the key.

        """
        self._pending_operations[operation.id] = operation

    def update_operation(self, operation: TradingOperation) -> None:
        """Update an operation in the operations book.

        Args:
        ----
            operation: The operation to update.

        """
        del self._MAPPING[operation.previous_status][operation.id]
        self._MAPPING[operation.status][operation.id] = operation

    def change_trading_fee_type(
        self, operation_id: str, trading_fee_type: TradingFeeType
    ) -> None:
        """Change the trading fee type of a submitted operation in the operations book.

        Args:
        ----
            operation_id: The id of the operation to change the trading fee type of.
            trading_fee_type: The new trading fee type.

        """
        # Assert that the operation has a trading_fee_type attribute
        if not hasattr(self._submitted_operations[operation_id], "trading_fee_type"):
            raise ValueError("Operation has no trading_fee_type attribute")
        # Assert that the trading_fee_type is valid
        if trading_fee_type not in [TradingFeeType.MAKER, TradingFeeType.TAKER]:
            raise ValueError("Invalid trading fee type")
        self._submitted_operations[operation_id].trading_fee_type = trading_fee_type

    @property
    def pending_operations(self) -> list[TradingOperation]:
        """Get all pending operations in the operations book."""
        return list(self._pending_operations.values())

    @property
    def submitted_operations(self) -> list[TradingOperation]:
        """Get all submitted operations in the operations book."""
        return list(self._submitted_operations.values())

    @property
    def filled_operations(self) -> list[TradingOperation]:
        """Get all filled operations in the operations book."""
        return list(self._filled_operations.values())

    @property
    def canceled_operations(self) -> list[TradingOperation]:
        """Get all canceled operations in the operations book."""
        return list(self._canceled_operations.values())
