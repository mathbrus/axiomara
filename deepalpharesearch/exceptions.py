class DataDownloadFailedException(Exception):
    """Exception raised when data download fails."""

    def __init__(self, message: str):
        """Initialize the exception with an error message.

        Args:
        ----
            message: The error message.

        """
        self.message = message
        super().__init__(self.message)


class DataNotAvailableException(Exception):
    """Exception raised when data is not available."""

    def __init__(self, message: str):
        """Initialize the exception with an error message.

        Args:
        ----
            message: The error message.

        """
        self.message = message
        super().__init__(self.message)


class StrategyLoadingError(Exception):
    """Exception raised when a strategy loading fails."""

    def __init__(self, message: str):
        """Initialize the exception with an error message.

        Args:
        ----
            message: The error message.

        """
        self.message = message
        super().__init__(self.message)


class StrategyValidationError(Exception):
    """Exception raised when a strategy validation fails."""

    def __init__(self, message: str):
        """Initialize the exception with an error message.

        Args:
        ----
            message: The error message.

        """
        self.message = message
        super().__init__(self.message)


class StrategyMetadataGenerationError(Exception):
    """Exception raised when a strategy metadata generation fails."""

    def __init__(self, message: str):
        """Initialize the exception with an error message.

        Args:
        ----
            message: The error message.

        """
        self.message = message
        super().__init__(self.message)


class StrategyUploadingError(Exception):
    """Exception raised when a strategy upload fails."""

    def __init__(self, message: str):
        """Initialize the exception with an error message.

        Args:
        ----
            message: The error message.

        """
        self.message = message
        super().__init__(self.message)


class StrategyMetadataInsertionError(Exception):
    """Exception raised when a strategy metadata insertion fails."""

    def __init__(self, message: str):
        """Initialize the exception with an error message.

        Args:
        ----
            message: The error message.

        """
        self.message = message
        super().__init__(self.message)
