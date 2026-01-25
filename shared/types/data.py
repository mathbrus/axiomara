from enum import Enum


class MarketDataType(Enum):
    """Type of market data.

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


class ExperimentStatus(Enum):
    """Status of an experiment.

    Attributes
    ----------
        RUNNING (str): Running experiment.
        SUCCESS (str): Success experiment.
        FAILED (str): Failed experiment.

    """

    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"

    def __str__(self):
        return f"{self.name.lower()}"


class StrategyInsertionStatus(Enum):
    """Status of a strategy insertion.

    Attributes
    ----------
        SUCCESS (str): Success strategy insertion.
        FAILED (str): Failed strategy insertion.

    """

    SUCCESS = "success"
    FAILED = "failed"

    def __str__(self):
        return f"{self.name.lower()}"


class AgentStatus(Enum):
    """Status of agent processing.

    Attributes
    ----------
        RUNNING (str): Running agent session or run.
        SUCCESS (str): Success agent session or run.
        FAILED (str): Failed agent session or run.

    """

    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"

    def __str__(self):
        return f"{self.name.lower()}"
