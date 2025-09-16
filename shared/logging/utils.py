import logging
import os

from deepalpharesearch.logging.config import (
    TRIAL_LOGS_DIR,
    TRIAL_LOGS_FILE_PATH,
    TRIAL_TRACEBACK_FILE_PATH,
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

    os.makedirs(TRIAL_LOGS_DIR, exist_ok=True)

    # Normal log handler
    handler = logging.FileHandler(TRIAL_LOGS_FILE_PATH.format(trial_id=trial_id))
    logger.addHandler(handler)

    # Traceback log handler + logger
    trace_handler = logging.FileHandler(
        TRIAL_TRACEBACK_FILE_PATH.format(trial_id=trial_id)
    )
    trace_handler.setLevel(logging.ERROR)
    trace_logger = logging.getLogger(f"{__name__}.traceback")
    trace_logger.setLevel(logging.ERROR)
    trace_logger.addHandler(trace_handler)

    return handler, trace_handler, trace_logger
