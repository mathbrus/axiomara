"""Models for the DeepAlphaResearch API client."""

from .shared import (
    ExperimentsModel,
    MasterMarketDataModel,
    StrategiesModel,
    TrialsModel,
)
from .experiments import (
    BenchmarkPerformanceResponseModel,
    ExperimentConfig,
)
from .market_data import (
    CreateMarketDataObjectRequest,
    MarketDataResponseModel,
)
from .strategies import StrategyCodeModel, StrategyConfig
from .trials import (
    TrialLogsModel,
    TrialOperationsModel,
    TrialPerformanceModel,
    TrialTracebackModel,
)
from .agent import (
    AgentRunRequest,
    AgentRunResponse,
    AgentAcceptRequest,
    AgentAcceptResponse,
    AgentLogsModel,
    AgentNodeMetricsModel,
    RunMetadataModel,
    AgentSessionMetadataModel,
    LLMRunConfig,
)

__all__ = [
    # Shared models
    "ExperimentsModel",
    "StrategiesModel",
    "TrialsModel",
    "MasterMarketDataModel",
    # Experiments
    "ExperimentConfig",
    "BenchmarkPerformanceResponseModel",
    # Market Data
    "CreateMarketDataObjectRequest",
    "MarketDataResponseModel",
    # Strategies
    "StrategyConfig",
    "StrategyCodeModel",
    # Trials
    "TrialPerformanceModel",
    "TrialOperationsModel",
    "TrialLogsModel",
    "TrialTracebackModel",
    # Agent
    "AgentRunRequest",
    "AgentRunResponse",
    "AgentAcceptRequest",
    "AgentAcceptResponse",
    "AgentLogsModel",
    "AgentNodeMetricsModel",
    "RunMetadataModel",
    "AgentSessionMetadataModel",
    "LLMRunConfig",
]
