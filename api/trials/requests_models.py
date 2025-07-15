"""Request models for the trials API endpoints.

This module defines Pydantic models for validating and structuring incoming API
requests related to trials and performance data.
"""

from pydantic import BaseModel, Field


class PerformanceRequest(BaseModel):
    """Request model for performance data retrieval.

    Attributes
    ----------
        trial_id: The unique identifier of the trial to retrieve performance for.

    """

    trial_id: str = Field(..., description="Trial ID")


class TrialsRequest(BaseModel):
    """Request model for trial data retrieval.

    Attributes
    ----------
        experiment_id: The unique identifier of the experiment to retrieve trials for.

    """

    experiment_id: str = Field(..., description="Experiment ID")
