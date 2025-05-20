from pydantic import BaseModel, Field

class OHLCVRequest(BaseModel):
    exchange: str = Field(..., description="Exchange name")
    pair: str = Field(..., description="Trading pair")
    start: int = Field(..., description="Start timestamp (inclusive)")
    end: int = Field(..., description="End timestamp (inclusive)")

class OHLCVTimeRangeRequest(BaseModel):
    exchange: str = Field(..., description="Exchange name")
    pair: str = Field(..., description="Trading pair")

class PerformanceRequest(BaseModel):
    trial_id: str = Field(..., description="Trial ID")

class TrialsRequest(BaseModel):
    experiment_id: str = Field(..., description="Experiment ID") 