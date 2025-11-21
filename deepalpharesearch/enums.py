from enum import Enum


class State(Enum):
    """Application states for the trading bot.

    This enum defines the possible states that the trading bot application
    can be in during its lifecycle.

    """

    RUNNING = 1
    STOPPED = 2
    # RELOAD_CONFIG = 3

    def __str__(self):
        """Return the string representation of the state.

        Returns
        -------
            The lowercase name of the state.

        """
        return f"{self.name.lower()}"
