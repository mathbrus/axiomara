from enum import Enum


class State(Enum):
    """
    Bot application states.
    """

    RUNNING = 1
    STOPPED = 2
    # RELOAD_CONFIG = 3

    def __str__(self):
        """
        Return the string representation of the state.

        Returns
        -------
            The lowercase name of the state.
        """
        return f"{self.name.lower()}"
