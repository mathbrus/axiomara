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
│   ├── scenarios.py         # Test scenario definitions
│   ├── mock_market_data.py  # Hardcoded market data per scenario
│   └── expected_results.py  # Expected results per scenario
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

### Running Specific Scenarios

You can run tests for specific scenarios using pytest's `-k` option:

```bash
# Run only uptrend scenario
./tests/integration/run_tests.sh -v -k "uptrend"

# Run only downtrend scenario
./tests/integration/run_tests.sh -v -k "downtrend"
```

### Manual Execution

If you prefer to run tests manually:

```bash
# Start infrastructure
docker compose up -d postgres redis minio api trading_engine


# Run all integration tests (all scenarios) in the test container
docker compose --profile test_integration run --rm test_integration pytest tests/integration/ -v

# Run specific test (all scenarios)
docker compose --profile test_integration run --rm test_integration pytest tests/integration/test_experiment.py::test_simple_trend_strategy_experiment_e2e -v

# Run specific scenario only
docker compose --profile test_integration run --rm test_integration pytest tests/integration/test_experiment.py::test_simple_trend_strategy_experiment_e2e[uptrend] -v

# Clean up (removes volumes for clean state)
docker compose down -v
```

## Test Scenarios

The integration tests are parametrized to run for multiple scenarios:

- **UPTREND**: Steady upward price movement (0.1% increase per candle)
- **DOWNTREND**: Steady downward price movement (0.1% decrease per candle)
- **FLAT_TREND**: No significant price movement (oscillates around starting value)
- **NOISY_TREND**: Volatile price with significant fluctuations

Each scenario uses explicitly defined mock market data and expected results.

## Interpreting Results

### Successful Test Run

A successful test run will show:
- All scenarios passing
- Experiment status: SUCCESS
- Benchmark metrics validated
- Trial performance metrics validated
- Trial operations metrics validated

### Test Output

The tests provide detailed logging at each step:
- Experiment submission
- Experiment ID retrieval
- Experiment completion status
- Metrics retrieval and validation

## Test Configuration

The test configuration is defined in `conftest.py`:
- Uses SimpleTrendStrategy (version 2.0.0)
- 1 trial per experiment
- 20-minute time range (20 candles at 1-minute intervals)
- Initial investment: 100,000 USDT
- Test timeout: 600 seconds (10 minutes) per test, configured in `pytest.ini`

## Expected Results

Expected results are defined in `data/expected_results.py`. Initially, these are placeholders (`None`) and will be updated with actual values once determined through test runs.

## Mock Market Data

Mock market data is hardcoded in `data/mock_market_data.py`:
- All 20 candles explicitly defined for each scenario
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

## Contributing

When adding new test scenarios:
1. Add scenario to `data/scenarios.py`
2. Add mock data in `data/mock_market_data.py`
3. Add expected results in `data/expected_results.py`
4. The test will automatically run for the new scenario (parametrized via `@pytest.mark.parametrize`)
