class OrderError(Exception):
    """Exception raised for errors in order operations.

    This exception is raised when there are issues with order creation,
    modification, or execution.
    """

    def __init__(self, message):
        """Initialize the order error.

        Args:
        ----
            message: Error message describing the order operation failure.

        """
        super().__init__(message)
