class DataDownloadFailedException(Exception):
    """
    Exception raised when data download fails.
    """
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)

