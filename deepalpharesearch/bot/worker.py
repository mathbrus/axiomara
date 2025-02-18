"""
Worker class.
"""

import logging
import time
from collections.abc import Callable
from os import getpid
from typing import Any

from deepalpharesearch.bot.bot import deepalpharesearchBot
from deepalpharesearch.enums import State


logger = logging.getLogger(__name__)

class Worker:
    """
    Worker class, starting a routine.
    """

    def __init__(self) -> None:
        """
        Init all variables and objects the bot needs to work
        """
        self._init()

        self._heartbeat_msg: float = 0

    def _init(self) -> None:

        # Init the instance of the bot
        self.bot = deepalpharesearchBot()

        # TODO: Implement the config file
        # internals_config = self._config.get("internals", {})
        # self._throttle_secs = internals_config.get("process_throttle_secs", PROCESS_THROTTLE_SECS)
        # self._heartbeat_interval = internals_config.get("heartbeat_interval", 60)

        # Temporary values set for testing
        self._throttle_secs = 5  # sec
        self._heartbeat_interval = 30  # sec

        logger.debug(
            f"Worker object initialised."
        )

    def run(self) -> None:
        state = None
        while True:
            state = self._worker()

    def _worker(self) -> State:
        """
        The main routine that runs each throttling iteration and handles the states.
        :param old_state: the previous service state from the previous call
        :return: current service state
        """
        state = self.bot.state

        # TODO : Implement state transitions
        # # Log state transition
        # if state != old_state:
        #     if old_state != State.RELOAD_CONFIG:
        #         self.bot.notify_status(f"{state.name.lower()}")

        #     logger.info(
        #         f"Changing state{f' from {old_state.name}' if old_state else ''} to: {state.name}"
        #     )
        #     if state == State.RUNNING:
        #         self.bot.startup()

        #     if state == State.STOPPED:
        #         self.bot.check_for_open_trades()

        #     # Reset heartbeat timestamp to log the heartbeat message at
        #     # first throttling iteration when the state changes
        #     self._heartbeat_msg = 0

        if state == State.STOPPED:

            self._throttle(func=self._process_stopped, throttle_secs=self._throttle_secs)

        if state == State.RUNNING:

            self._throttle(func=self._process_running, throttle_secs=self._throttle_secs)

        if self._heartbeat_interval:
            now = time.time()
            if (now - self._heartbeat_msg) > self._heartbeat_interval:
                logger.info(
                    f"Bot heartbeat. PID={getpid()}, state='{state.name}'"
                )
                self._heartbeat_msg = now

        return state

    def _throttle(
        self,
        func: Callable[..., Any],
        throttle_secs: float,
        *args,
        **kwargs,
    ) -> Any:
        """
        Throttles the given callable that it
        takes at least `min_secs` to finish execution.
        :param func: Any callable
        :param throttle_secs: throttling iteration execution time limit in seconds
        :return: Any (result of execution of func)
        """
        last_throttle_start_time = time.time()
        logger.debug("========================================")
        result = func(*args, **kwargs)
        time_passed = time.time() - last_throttle_start_time
        sleep_duration = throttle_secs - time_passed
        sleep_duration = max(sleep_duration, 0.0)

        logger.debug(
            f"Throttling with '{func.__name__}()': sleep for {sleep_duration:.2f} s, "
            f"last iteration took {time_passed:.2f} s."
        )
        self._sleep(sleep_duration)
        return result
    
    @staticmethod
    def _sleep(sleep_duration: float) -> None:
        """Local sleep method - to improve testability"""
        time.sleep(sleep_duration)

    def _process_stopped(self) -> None:
        self.bot.process_stopped()

    def _process_running(self) -> None:
        self.bot.process()

    def exit(self) -> None:
        logger.info(
            f"Exiting worker process."
        )
        if self.bot:
            self.bot.cleanup()
