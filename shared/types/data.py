from enum import Enum

class MarketDataType(Enum):
    """Type of market data.

    This enum represents the different types of market data that can be stored in the database.

    Attributes
    ----------
        NEW (str): New market data.
        REUSED (str): Reused market data.
        EXTENDED (str): Extended market data.

    """

    NEW = "new"
    REUSED = "reused"
    EXTENDED = "extended"

    def __str__(self):
        return f"{self.name.lower()}"
    

class MarketDataStatus(Enum):
    """Status of market data.

    This enum represents the different statuses of market data that can be stored in the database.

    Attributes
    ----------
        DOWNLOADING (str): Downloading market data.
        SUCCESS (str): Success market data.
        FAILED (str): Failed market data.

    """

    DOWNLOADING = "downloading"
    SUCCESS = "success"
    FAILED = "failed"

    def __str__(self):
        return f"{self.name.lower()}"
    

class TrialStatus(Enum):
    """Status of a trial.

    This enum represents the different statuses of a trial that can be stored in the database.

    Attributes
    ----------
        RUNNING (str): Running trial.
        SUCCESS (str): Success trial.   
        FAILED (str): Failed trial.

    """

    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"

    def __str__(self):
        return f"{self.name.lower()}"