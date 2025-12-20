import logging

from shared.logging.logs import LOG_MESSAGES, LogKey


class EventLogger:
    """Event logger class that logs messages using
    predefined templates and severity levels.

    Attributes
    ----------
        logger: The logger to log to.

    """

    def __init__(self, logger: logging.Logger):
        """Initialize the event logger."""
        self.logger = logger

    def log(self, log_key: LogKey, exc: bool = False, **kwargs):
        """Logs a message using predefined templates and severity levels.

        Args:
        ----
            log_key: The key of the log to log.
            exc: Whether to log an exception.
            kwargs: The keyword arguments to log.

        """
        if log_key not in LOG_MESSAGES:
            self.logger.warning(f"Unknown log key: {log_key}")
            return

        log_def = LOG_MESSAGES[log_key]
        level = log_def["level"]
        message_template = log_def["message"]

        try:
            message = message_template.format(**kwargs)
        except KeyError as e:
            self.logger.error(f"Missing placeholder {e} for log key {log_key}")
            return

        self.logger.log(level, f"[{log_key.value}] {message}", exc_info=exc)

    def test_log(self, level: int, message: str):
        """Method that can be used to log messages for testing purposes."""
        self.logger.log(level, message)
