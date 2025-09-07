class DataDownloadFailedException(Exception):
    """Exception raised when data download fails.
    """

    def __init__(self, message: str):
        """Initialize the exception with an error message.

        Args:
        ----
            message: The error message describing why the data download failed.

        """
        self.message = message
        super().__init__(self.message)


class DataNotAvailableException(Exception):
    """Exception raised when data is not available.
    """

    def __init__(self, message: str):
        """Initialize the exception with an error message.

        Args:
        ----
            message: The error message describing why the data is not available.

        """
        self.message = message
        super().__init__(self.message)



class StrategyLoadingError(Exception):
    """Exception raised when a strategy loading fails.
    """
    
    
    def __init__(self, message: str):
        """Initialize the exception with an error message.

        Args:
        ----
            message: The error message describing why the strategy loading failed.

        """
        self.message = message
        super().__init__(self.message)

class StrategyValidationError(Exception):
    """Exception raised when a strategy validation fails.
    """

    def __init__(self, message: str):
        """Initialize the exception with an error message.

        Args:
        ----
            message: The error message describing why the strategy validation failed.

        """
        self.message = message
        super().__init__(self.message)


class StrategyMetadataGenerationError(Exception):
    """Exception raised when a strategy metadata generation fails.
    """

    def __init__(self, message: str):
        """Initialize the exception with an error message.

        Args:
        ----
            message: The error message describing why the strategy metadata generation failed.

        """
        self.message = message
        super().__init__(self.message)


class StrategyUploadError(Exception):
    """Exception raised when a strategy upload fails.
    """

    def __init__(self, message: str):
        """Initialize the exception with an error message.

        Args:
        ----
            message: The error message describing why the strategy upload failed.

        """
        self.message = message
        super().__init__(self.message)


class StrategyMetadataInsertionError(Exception):
    """Exception raised when a strategy metadata insertion fails.
    """

    def __init__(self, message: str):
        """Initialize the exception with an error message.

        Args:
        ----
            message: The error message describing why the strategy metadata insertion failed.

        """
        self.message = message
        super().__init__(self.message)