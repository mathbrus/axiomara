class DataDownloadFailedException(Exception):
    """
    Exception raised when data download fails.
    """
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)

class DataNotAvailableException(Exception):
    """
    Exception raised when data is not available.
    """
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)

