class OrderError(Exception):
    """
    Exception raised for errors in order operations.

    This exception is raised when there are issues with order creation,
    modification, or execution. It provides detailed error messages to
    help diagnose and handle order-related problems.

    Attributes
    ----------
        message: Detailed error message describing the order
            operation failure.
    """

    def __init__(self, message: str):
        """
        Initialize the order error.

        Args:
        ----
            message: Error message describing the order operation
                failure. Should provide specific details about what went
                wrong with the order.

        Example:
        -------
            >>> raise OrderError("Insufficient balance for order execution")
        """
        super().__init__(message)
