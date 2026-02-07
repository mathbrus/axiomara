# Integration Tests

This directory contains end-to-end integration tests for the DeepAlpha Research trading engine. These tests validate the complete flow from API request submission through experiment execution to result validation, involving all system components (API, Redis, trading engine, PostgreSQL, MinIO).

## Test Infrastructure

The integration tests use Docker Compose to spin up the required infrastructure:
- PostgreSQL database
- Redis message queue
- MinIO object store
- FastAPI backend
- Trading engine

## Directory Structure

```
tests/integration/
├── __init__.py
├── conftest.py              # Pytest fixtures for test setup
├── test_experiment.py       # Main end-to-end integration test
├── pytest.ini               # Pytest configuration (timeout: 600s)
├── run_tests.sh             # Test execution script
├── Dockerfile.test          # Docker image for running tests
├── README.md                # This file
├── data/
│   ├── __init__.py
│   ├── scenarios.py         # Test scenario definitions (market patterns)
│   ├── market_data/
│   │   ├── __init__.py
│   │   └── mock_market_data.py  # Hardcoded OHLCV data per scenario
│   └── strategies/
│       ├── __init__.py          # TestStrategy enum + STRATEGY_REGISTRY
│       ├── simple_trend/
│       │   ├── __init__.py
│       │   ├── config.py            # Experiment config for SimpleTrendStrategy
│       │   ├── expected_results.py  # Expected results per scenario
│       │   └── calculator.py        # Offline script to simulate and derive expected results
│       ├── mean_reversion/
│       │   ├── __init__.py
│       │   ├── config.py            # Experiment config for MeanReversionStrategy
│       │   └── expected_results.py  # Expected results per scenario (placeholder)
│       └── momentum/
│           ├── __init__.py
│           ├── config.py            # Experiment config for MomentumStrategy
│           └── expected_results.py  # Expected results per scenario (placeholder)
└── utils/
    ├── __init__.py
    ├── api/                 # API client utilities
    │   ├── __init__.py
    │   ├── experiments.py   # Experiment API operations
    │   ├── trials.py        # Trial API operations
    │   └── metrics.py       # Metrics API operations
    └── database/            # Database setup utilities
        ├── __init__.py
        └── market_data.py   # Market data setup functions
```

## Running Tests

### Using the Test Execution Script (Recommended)

The easiest way to run the integration tests is using the provided script:

```bash
# Make sure the script is executable (if needed)
chmod +x tests/integration/run_tests.sh

# Run the tests
./tests/integration/run_tests.sh
```

This script will:
1. Build docker compose services
2. Start all required services (postgres, redis, minio, api, trading_engine)
3. Wait for services to be ready
4. Run the integration tests
5. Stop services and clean up volumes

### Rebuilding Docker Containers

```bash
# Force rebuild without cache
./tests/integration/run_tests.sh --no-cache
```

### Printing Experiment Logs

You can print experiment logs after completion (before running test validations) using the `--print-logs` flag:

```bash
# Print experiment logs after completion
./tests/integration/run_tests.sh --print-logs
```

This is useful for debugging experiment execution issues. The logs will be printed to the logger output after the experiment finishes and before any test validations run.

You can combine flags:

```bash
# Rebuild without cache and print logs
./tests/integration/run_tests.sh --no-cache --print-logs
```

### Running Specific Scenarios or Strategies

You can run tests for specific scenarios or strategies using pytest's `-k` option:

```bash
# Run only uptrend scenario (all strategies)
./tests/integration/run_tests.sh -v -k "uptrend"

# Run only simple_trend strategy (all scenarios)
./tests/integration/run_tests.sh -v -k "simple_trend"

# Run a specific strategy + scenario combination
./tests/integration/run_tests.sh -v -k "simple_trend and uptrend"
```

### Manual Execution

If you prefer to run tests manually:

```bash
# Start infrastructure
docker compose up -d postgres redis minio api trading_engine


# Run all integration tests (all strategies x all scenarios) in the test container
docker compose --profile test_integration run --rm test_integration pytest tests/integration/ -v

# Run specific scenario only
docker compose --profile test_integration run --rm test_integration pytest tests/integration/ -v -k "uptrend"

# Run specific strategy only
docker compose --profile test_integration run --rm test_integration pytest tests/integration/ -v -k "simple_trend"

# Clean up (removes volumes for clean state)
docker compose down -v
```

## Test Scenarios

The integration tests are parametrized to run for multiple market scenarios:

- **UPTREND**: Steady upward price movement (0.1% increase per candle)
- **DOWNTREND**: Steady downward price movement (0.1% decrease per candle)
- **FLAT_TREND**: No significant price movement (oscillates around starting value)
- **NOISY_TREND**: Volatile price with significant fluctuations

Each scenario uses explicitly defined mock market data. Scenarios are strategy-agnostic (the same price data is used for all strategies).

Further scenarios can be added when needed.

## Test Strategies

The integration tests are also parametrized to run for multiple trading strategies:

- **SIMPLE_TREND**: SimpleTrendStrategy - trend-following based on lookback comparison
- **MEAN_REVERSION**: MeanReversionStrategy - Bollinger Bands + RSI based
- **MOMENTUM**: MomentumStrategy - MACD + volume analysis based

Each strategy has its own configuration and expected results under `data/strategies/`.

## Interpreting Results

### Successful Test Run

A successful test run will show:
- All strategy x scenario combinations passing
- Experiment status: SUCCESS
- Benchmark metrics validated
- Trial performance metrics validated
- Trial operations metrics validated

### Test Output

The tests provide detailed logging at each step if it fails:
- Experiment submission
- Experiment ID retrieval
- Experiment completion status
- Metrics retrieval and validation

## Test Configuration

Each strategy's test configuration is defined in its own `config.py` under `data/strategies/<strategy_name>/`.

## Expected Results

Expected results are defined per strategy in `data/strategies/<strategy_name>/expected_results.py`. When expected values are `None`, the corresponding assertions are skipped (useful for strategies where expected results haven't been determined yet).

## Mock Market Data

Mock market data is hardcoded in `data/market_data/mock_market_data.py`:
- All candles explicitly defined for each scenario
- Timestamps in milliseconds
- OHLCV format with consistent relationships

## Test Utilities

The `utils/` directory provides helper functions for tests:

- **API Utilities** (`utils/api/`): Functions to interact with the FastAPI backend
  - `experiments.py`: Create experiments, check status, wait for completion
  - `trials.py`: Get trial IDs, information, and logs
  - `metrics.py`: Retrieve benchmark, performance, and operations metrics

- **Database Utilities** (`utils/database/`): Functions to set up test data
  - `market_data.py`: Set up mock market data in PostgreSQL

## Adding New Scenarios

When adding new test scenarios:
1. Add scenario to `data/scenarios.py`
2. Add mock data in `data/market_data/mock_market_data.py`
3. Add expected results in each strategy's `expected_results.py`
4. The test will automatically run for the new scenario (parametrized via `@pytest.mark.parametrize`)

## Adding New Strategies

When adding a new strategy:
1. Create a new directory under `data/strategies/<strategy_name>/`
2. Add `__init__.py`, `config.py`, and `expected_results.py`
3. Register the strategy in `data/strategies/__init__.py` (add to `TestStrategy` enum and `STRATEGY_REGISTRY`)
4. The test will automatically run for the new strategy (parametrized via `@pytest.mark.parametrize`)
