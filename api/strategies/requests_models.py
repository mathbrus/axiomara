"""Request models for the strategies API endpoints.

This module defines Pydantic models for validating and structuring incoming API
requests related to strategy management.
"""

from pydantic import BaseModel, Field


class StrategyNameRequest(BaseModel):
    """Request model for strategy name parameter (mirrors StrategyNameModel)."""

    name: str = Field(..., description="Strategy name")
