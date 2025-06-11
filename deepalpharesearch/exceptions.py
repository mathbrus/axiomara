class DataDownloadFailedException(Exception):
    """
    Exception raised when data download fails.
    """

    def __init__(self, message: str):
        """
        Initialize the exception with an error message.

        Args:
        ----
            message: The error message describing why the data download failed.
        """
        self.message = message
        super().__init__(self.message)


class DataNotAvailableException(Exception):
    """
    Exception raised when data is not available.
    """

    def __init__(self, message: str):
        """
        Initialize the exception with an error message.

        Args:
        ----
            message: The error message describing why the data is not available.
        """
        self.message = message
        super().__init__(self.message)
