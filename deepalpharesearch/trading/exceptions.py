class BacktestingCycleStopSignal(Exception):
    """Exception raised when the backtesting cycle should be stopped."""

    def __init__(self, message: str):
        """Initialize the exception with an error message.

        Args:
        ----
            message: The error message describing why the
                backtesting cycle should be stopped.

        """
        self.message = message
        super().__init__(self.message)


class TradingOperationError(Exception):
    """Exception raised for errors in trading operations.

    This exception is raised when there are issues with trading operation
    creation, modification, or execution. It provides detailed error messages to
    help diagnose and handle operation-related problems.

    Attributes
    ----------
        message: Detailed error message describing the operation
            failure.

    """

    def __init__(self, message: str):
        """Initialize the trading operation error.

        Args:
        ----
            message: Error message describing the operation failure.
                Should provide specific details about what went wrong.

        """
        super().__init__(message)
