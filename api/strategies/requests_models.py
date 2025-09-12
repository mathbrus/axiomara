"""Request models for the strategies API endpoints.

This module defines Pydantic models for validating and structuring incoming API
requests related to strategy management.
"""

from pydantic import BaseModel, Field


class StrategyConfig(BaseModel):
    """Configuration model for strategy insertion.

    Attributes
    ----------
        raw_code: The raw code of the strategy

    """

    raw_code: str = Field(..., description="The raw code of the strategy")
