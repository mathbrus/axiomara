import logging
import os

from shared.logging.config import (
    LOCAL_TRIAL_LOGS_DIR,
    LOCAL_TRIAL_LOGS_FILE_PATH,
    LOCAL_TRIAL_TRACEBACK_FILE_PATH,
)


def prepare_trial_logging(trial_id: str, logger: logging.Logger):
    """Prepare the logging for a trial.

    Args:
    ----
        trial_id: The ID of the trial.
        logger: The logger to add the handlers to.

    Returns:
    -------
        A tuple of (handler, trace_handler, trace_logger)
        or (None, None, None) if test trial.

    """
    # If test trial, we don't want to log to files
    if "TEST_TRIAL_ID" in trial_id:
        return None, None, None

    os.makedirs(LOCAL_TRIAL_LOGS_DIR, exist_ok=True)

    # Logs handler
    logs_handler = logging.FileHandler(
        LOCAL_TRIAL_LOGS_FILE_PATH.format(trial_id=trial_id)
    )
    logs_handler.setLevel(logging.DEBUG)
    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s:%(funcName)s:" "%(lineno)d - %(message)s"
    )
    logs_handler.setFormatter(formatter)
    logger.addHandler(logs_handler)

    # Traceback log handler + logger
    traceback_handler = logging.FileHandler(
        LOCAL_TRIAL_TRACEBACK_FILE_PATH.format(trial_id=trial_id)
    )
    traceback_handler.setLevel(logging.ERROR)
    traceback_logger = logging.getLogger(f"{__name__}.traceback")
    traceback_logger.setLevel(logging.ERROR)
    traceback_logger.addHandler(traceback_handler)

    return logs_handler, traceback_handler, traceback_logger
