"""Request and response models for strategies API endpoints."""

from pydantic import BaseModel, Field


class StrategyConfig(BaseModel):
    """Configuration model for strategy insertion.

    Attributes
    ----------
        raw_code: The raw code of the strategy

    """

    raw_code: str = Field(..., description="The raw code of the strategy")


class StrategyCodeModel(BaseModel):
    """Model for the strategy code."""

    code: str
