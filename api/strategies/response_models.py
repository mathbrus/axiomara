"""Response models for the strategies API endpoints.

This module defines Pydantic models for structuring API responses related to
strategy management.
"""

from typing import Any, List

from pydantic import BaseModel, Field


class StrategyParameter(BaseModel):
    """Model for strategy parameter information.

    Attributes
    ----------
        name: The name of the parameter.
        param_type: The type of the parameter.
        description: Description of the parameter.
        default_value: Default value of the parameter.
        required: Whether the parameter is required.

    """

    name: str = Field(..., description="Parameter name")
    param_type: str = Field(..., description="Parameter type")
    description: str = Field(..., description="Parameter description")
    default_value: Any = Field(None, description="Default value")
    required: bool = Field(..., description="Whether parameter is required")


class StrategyModel(BaseModel):
    """Model for strategy information.

    Attributes
    ----------
        name: The name of the strategy.
        parameters: List of strategy parameters.

    """

    name: str = Field(..., description="Strategy name")
    parameters: List[StrategyParameter] = Field(..., description="Strategy parameters")


class StrategyNameModel(BaseModel):
    """Model for strategy name information.

    Attributes
    ----------
        name: The name of the strategy.

    """

    name: str = Field(..., description="Strategy name")
