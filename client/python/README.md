# DeepAlpha Research Python Client

Python client library for interacting with the DeepAlphaResearch API. This package provides a clean, Pythonic interface for all API endpoints with full type hints and Pydantic model validation.

## Installation

This package is typically built and installed locally. To install in a Jupyter notebook environment:

### Option 1: Install directly from the source directory

Navigate to the `client/python/` directory and install:

```bash
cd client/python
pip install .
```

### Option 2: Build a wheel and install it

Build a distribution package:

```bash
cd client/python
python setup.py sdist bdist_wheel
```

Then install the built wheel:

```bash
pip install dist/deepalpharesearch_client-*.whl
```

### Option 3: Install from Jupyter notebook

You can also install directly from a Jupyter notebook cell:

```python
import sys
!{sys.executable} -m pip install /path/to/client/python
```

**Note:** Replace `/path/to/client/python` with the actual path to the `client/python` directory.

## Quick Start

```python
from deepalpharesearch_client import Client, ExperimentConfig

# Initialize client
client = Client(base_url="http://localhost:8000")

# List all experiments
experiments = client.experiments.list()
print(f"Found {len(experiments)} experiments")

# Create a new experiment
config = ExperimentConfig(
    number_of_trials=10,
    strategy_name="MyStrategy",
    strategy_version="1.0.0",
    strategy_parameters={"param1": [1, 2, 3]},
    trading_eac=[("binance", "BTC/USDT")],
    benchmark_eac=("binance", "BTC/USDT"),
    since="2024-01-01T00:00:00Z",
    until="2024-01-31T23:59:59Z",
    candle_interval="1h",
    portfolio_currency="USDT",
    initial_investment={"binance": 1000.0},
    backtesting_cycle_window=3600000,
    max_backtesting_cycles=1000
)
result = client.experiments.create(config)

# Get benchmark metrics
metrics = client.experiments.get_benchmark_metrics(experiment_id="exp_123")
```

## Client Configuration

The `Client` class accepts optional parameters:

- `base_url` (str, optional): The base URL for the API. Defaults to `http://localhost:8000`
- `timeout` (int, optional): Request timeout in seconds. Defaults to 30

```python
client = Client(
    base_url="https://api.example.com",
    timeout=60
)
```

## API Resources

### Experiments

Access via `client.experiments`:

- **`list() -> List[ExperimentsModel]`**: List all experiments
- **`create(config: ExperimentConfig) -> dict`**: Create a new experiment
- **`get_benchmark_metrics(experiment_id: str) -> List[BenchmarkPerformanceResponseModel]`**: Get benchmark performance metrics for an experiment

### Market Data

Access via `client.market_data`:

- **`list() -> List[MasterMarketDataModel]`**: List all market data objects
- **`get(market_data_object_id: str) -> List[MarketDataResponseModel]`**: Get OHLCV data for a specific market data object
- **`create(request: CreateMarketDataObjectRequest) -> dict`**: Create a new market data object

### Strategies

Access via `client.strategies`:

- **`list() -> List[StrategiesModel]`**: List all strategies
- **`get(strategy_name: str, strategy_version: str) -> StrategyCodeModel`**: Get strategy code for a specific strategy
- **`create(config: StrategyConfig) -> dict`**: Create a new strategy

### Trials

Access via `client.trials`:

- **`list(experiment_id: str) -> List[TrialsModel]`**: List all trials for an experiment
- **`get_performance_metrics(trial_id: str) -> List[TrialPerformanceModel]`**: Get performance metrics for a trial
- **`get_operations_metrics(trial_id: str) -> List[TrialOperationsModel]`**: Get operations metrics for a trial
- **`get_logs(trial_id: str) -> TrialLogsModel`**: Get logs for a trial
- **`get_traceback(trial_id: str) -> Optional[TrialTracebackModel]`**: Get traceback for a trial (returns `None` if no traceback exists)

### Agent

Access via `client.agent`:

- **`run(request: AgentRunRequest, timeout: int = 300) -> AgentRunResponse`**: Run a single iteration of the agent
- **`accept(request: AgentAcceptRequest) -> AgentAcceptResponse`**: Accept the agent's result and save it as a strategy
- **`get_logs(session_id: str) -> AgentLogsModel`**: Get agent logs for a given session
- **`get_node_metrics(session_id: str) -> List[AgentNodeMetricsModel]`**: Get node execution metrics for an agent session
- **`get_metadata(session_id: str) -> AgentSessionMetadataModel`**: Get aggregated metadata for an agent session
- **`list_sessions() -> List[AgentSessionsModel]`**: List all agent sessions
- **`get_session(session_id: str) -> AgentSessionsModel`**: Get a specific agent session

## Models

All Pydantic models are included in the package (self-contained). You can import commonly used models directly:

```python
from deepalpharesearch_client import (
    Client,
    ExperimentConfig,
    ExperimentsModel,
    StrategiesModel,
    TrialsModel,
)
```

Or import specific models from the models module:

```python
from deepalpharesearch_client.models import (
    # Shared models
    ExperimentsModel,
    StrategiesModel,
    TrialsModel,
    MasterMarketDataModel,
    # Experiments
    ExperimentConfig,
    BenchmarkPerformanceResponseModel,
    # Market Data
    CreateMarketDataObjectRequest,
    MarketDataResponseModel,
    # Strategies
    StrategyConfig,
    StrategyCodeModel,
    # Trials
    TrialPerformanceModel,
    TrialOperationsModel,
    TrialLogsModel,
    TrialTracebackModel,
    # Agent
    AgentLogsModel,
    AgentNodeMetricsModel,
    RunMetadataModel,
    AgentSessionMetadataModel,
)
```

## Error Handling

The client uses standard `requests` exceptions:

- `requests.exceptions.RequestException`: For network errors (connection issues, timeouts, etc.)
- `requests.exceptions.HTTPError`: For HTTP error status codes (4xx, 5xx)

Example:

```python
import requests

try:
    experiments = client.experiments.list()
except requests.exceptions.HTTPError as e:
    print(f"HTTP error: {e.response.status_code}")
except requests.exceptions.RequestException as e:
    print(f"Request failed: {e}")
```

## Example Usage

```python
from deepalpharesearch_client import Client, ExperimentConfig

# Initialize client
client = Client(base_url="http://localhost:8000")

# List all experiments
experiments = client.experiments.list()
print(f"Found {len(experiments)} experiments")

# Create a new experiment
config = ExperimentConfig(
    number_of_trials=10,
    strategy_name="MyStrategy",
    strategy_version="1.0.0",
    strategy_parameters={"param1": [1, 2, 3]},
    trading_eac=[("binance", "BTC/USDT")],
    benchmark_eac=("binance", "BTC/USDT"),
    since="2024-01-01T00:00:00Z",
    until="2024-01-31T23:59:59Z",
    candle_interval="1h",
    portfolio_currency="USDT",
    initial_investment={"binance": 1000.0},
    backtesting_cycle_window=3600000,
    max_backtesting_cycles=1000
)
result = client.experiments.create(config)

# Get benchmark metrics
metrics = client.experiments.get_benchmark_metrics(experiment_id="exp_123")

# List strategies
strategies = client.strategies.list()

# Get strategy code
code = client.strategies.get("MyStrategy", "1.0.0")

# List trials for an experiment
trials = client.trials.list(experiment_id="exp_123")

# Get trial performance metrics
performance = client.trials.get_performance_metrics(trial_id="trial_456")

# Agent operations
# Run an agent
from deepalpharesearch_client.models.agent import AgentRunRequest
run_request = AgentRunRequest(
    scenario="new_strategy",
    user_instructions="Create a simple moving average strategy",
    investment_committee_instructions="Focus on risk management"
)
run_result = client.agent.run(run_request)

# Get agent logs
logs = client.agent.get_logs(session_id=run_result.session_id)

# Get node metrics
node_metrics = client.agent.get_node_metrics(session_id=run_result.session_id)

# Get session metadata
metadata = client.agent.get_metadata(session_id=run_result.session_id)
```

## Requirements

- Python >= 3.8
- requests >= 2.32.5
- pydantic >= 2.12.5
