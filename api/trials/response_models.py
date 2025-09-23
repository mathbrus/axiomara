"""Response models for the trials API endpoints.

This module defines Pydantic models for structuring API responses related to trials
and performance data.
"""

from pydantic import BaseModel

from shared.postgres.models import TrialPerformanceModel, TrialsModel  # noqa


class TrialLogsModel(BaseModel):
    """Model for the trial logs."""

    logs: str


class TrialTracebackModel(BaseModel):
    """Model for the trial traceback."""

    traceback: str
