"""Response models for the Market Data API endpoints.

This module defines Pydantic models for structuring API responses related to
market data.
"""

from typing import List
from pydantic import BaseModel

# Imported here so that we just "forward" the models from this file
from shared.postgres.models import MarketDataModel, MasterMarketDataModel  # noqa

