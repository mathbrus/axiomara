import logging

from deepalpharesearch.enums import State

logger = logging.getLogger(__name__)


class deepalpharesearchBot():
    """
    Main class of the bot.
    """

    def __init__(self) -> None:
        """
        Init all variables and objects the bot needs to work
        """
        # TODO : Init bot state -- for now it is inited as started but we will change this
        self.state = State.RUNNING

        # TODO : remove temporary testing logic
        self.test_count = 0

    def process(self) -> None:
        """
        Bot running logic
        """
        logger.debug(
            f"Iterlation of running logic..."
        )
        self.test_count += 1
        if self.test_count > 5:
            self.state = State.STOPPED
    def process_stopped(self) -> None:
        """
        Bot logic when it stopped.
        """
        logger.debug(
            f"Bot waiting..."
        )

    def cleanup(self) -> None:
        """
        Cleanup bot resources
        """
        logger.debug(
            f"Cleaning-up logic..."
        )