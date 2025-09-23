"""Response models for the strategies API endpoints.

This module defines Pydantic models for structuring API responses related to
strategy management.
"""

from pydantic import BaseModel

# Imported here so that we just "forward" the models from this file
from shared.postgres.models import StrategiesModel  # noqa


class StrategyCodeModel(BaseModel):
    """Model for the strategy code."""

    code: str
