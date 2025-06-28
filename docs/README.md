# DeepAlphaResearch.ai Architecture Documentation

## Overview

DeepAlphaResearch.ai is a sophisticated trading research platform that consists of four main components:

1. **API Service** (`/api`): A FastAPI-based REST API that serves as the backend interface
2. **Trading Engine** (`/deepalpharesearch`): The core trading and research engine
3. **Shared Components** (`/shared`): Common utilities and models used across the platform
4. **Web Interface** (`/ui`): A Next.js-based frontend application for user interaction

## Getting Started

### Prerequisites

- **Docker and Docker Compose**: The only requirement to run this project is having Docker and Docker Compose installed on your system.

### Automated Testing

Every time you make a commit, the tests are automatically run locally in a dedicated Docker container to ensure code quality and functionality.

### Running the Application

1. **Start the application**:
   ```bash
   docker compose up --build
   ```

2. **Stop the application**:
   ```bash
   docker compose down -v
   ```

### Testing the Application

Once the application is running, you can test it by opening a new terminal and sending it a curl command. Here's an example:

```bash
curl -X POST http://localhost:8000/api/run-experiment \
  -H "Content-Type: application/json" \
  -d '{
    "experiment": {
      "id": "my_experiment2",
      "number_of_trials": 5
    },
    "strategy": {
      "module": "strategies_implementation.example_strategy",
      "name": "ExampleStrategy",
      "parameters": {
        "lookback_periods": [1, 10, 20, 30, 40]
      }
    },
    "trading": {
      "exchanges": ["binance", "bitfinex"],
      "pairs": ["BTC/USDT", "ETH/USDT"],
      "initial_investment": {
        "binance": {
          "USDT": 10000000.0,
          "BTC": 10.0,
          "ETH": 100.0
        },
        "bitfinex": {
          "USDT": 10000000.0,
          "BTC": 10.0,
          "ETH": 10.0
        }
      }
    },
    "time": {
      "start": "2025-03-12T00:00:00Z",
      "end": "2025-03-12T10:00:00Z",
      "candle_interval": "1m",
      "backtesting_cycle_window": 2400000
    },
    "system": {
      "max_backtesting_cycles": 20
    },
    "data": {
      "data_consistency_margin": 0.1
    }
  }'
```

### Accessing the Services

- **Web Interface (Next.js)**: `http://localhost:3000` - Main user interface for interacting with the platform
- **API Service (FastAPI)**: `http://localhost:8000` - Backend API endpoints
- **API Documentation**: `http://localhost:8000/docs` - Interactive Swagger documentation
- **API ReDoc**: `http://localhost:8000/redoc` - Alternative API documentation

## Architecture Diagram

```mermaid
graph TD
    subgraph Frontend
        UI[Web Interface]
    end

    subgraph API[API Service]
        FastAPI[FastAPI Server]
        DB[(Database)]
        Redis[(Redis PubSub)]
    end

    subgraph TradingEngine[Trading Engine]
        CommandHandler[Command Handler]
        Components[Core Components]
        StrategyImpl[Strategy Implementations]
        Trading[Trading Components]
    end

    subgraph Shared[Shared Components]
        Models[Data Models]
        Utils[Utilities]
    end

    UI --> FastAPI
    FastAPI --> DB
    FastAPI --> Redis
    Redis --> CommandHandler
    CommandHandler --> Components
    Components --> StrategyImpl
    Components --> Trading
    FastAPI --> Models
```

## Component Details

### 1. API Service (`/api`)

The API service is built using FastAPI and provides the following key features:

- **RESTful Endpoints**:
  - `/api/run-experiment`: Triggers new trading experiments
  - `/api/ohlcv/`: Retrieves OHLCV (Open, High, Low, Close, Volume) data
  - `/api/performance/{trial_id}`: Gets performance metrics for specific trials
  - `/api/available/ohlcv/`: Lists available market data
  - `/api/available/experiments/`: Lists all experiments
  - `/api/available/trials/{experiment_id}`: Lists trials for specific experiments

- **Key Files**:
  - `main.py`: Core API implementation
  - `requests_models.py`: Request validation models
  - `response_models.py`: Response data models
  - `db_config.py`: Database configuration
  - `pubsub.py`: Redis pub/sub integration

### 2. Trading Engine (`/deepalpharesearch`)

The trading engine is the core component that processes trading strategies and executes trades:

- **Key Features**:
  - Command-based architecture using Redis pub/sub
  - Modular strategy implementation
  - Real-time trading execution
  - Experiment management
  - Performance tracking

- **Key Files and Directories**:
  - `main.py`: Entry point for the trading engine
  - `command_handler.py`: Processes incoming commands
  - `commands_entrypoint.py`: Command routing
  - `config.yaml`: Configuration settings
  - `components/`: Core engine components (backtester, datadownloader, experimenter)
  - `strategies_implementation/`: Concrete trading strategy implementations
  - `strategy/`: Strategy framework and base classes
  - `trading/`: Trading execution logic (orders, wallet, engine, performance)

**Strategy Framework Details**:
- `strategy/`: Contains the abstract base classes and framework for creating trading strategies
  - `strategy.py`: Base `Strategy` class that all strategies must inherit from
  - `strategy_parameters.py`: Base parameter models for strategy configuration
- `strategies_implementation/`: Contains concrete strategy implementations
  - `example_strategy.py`: Sample strategy implementation demonstrating the framework
  - `strategy_parameters.py`: Strategy-specific parameter models

### 3. Shared Components (`/shared`)

The shared components provide common functionality used across the platform:

- **Key Features**:
  - Common data models
  - Database utilities
  - Shared type definitions

- **Key Files**:
  - `models.py`: Core data models
  - `pydantic_models.py`: Pydantic validation models
  - `db_utils.py`: Database utility functions
  - `table_types.py`: Database table type definitions

### 4. Web Interface (`/ui`)

The web interface is a Next.js application that provides a user-friendly frontend for interacting with the platform:

- **Key Features**:
  - Modern React-based user interface
  - Real-time data visualization
  - Experiment management dashboard
  - Performance monitoring

- **Key Files**:
  - `package.json`: Node.js dependencies and scripts
  - `src/`: React components and application logic
  - `Dockerfile`: Container configuration for the UI service

## Data Flow

1. **User Interaction**:
   - Users interact with the system through the Next.js web interface (port 3000)
   - UI components communicate with the API endpoints (port 8000)
   - Requests are validated using Pydantic models

2. **Command Processing**:
   - API publishes commands to Redis
   - Trading engine subscribes to commands
   - Command handler processes and routes commands

3. **Strategy Execution**:
   - Core components orchestrate the execution
   - Strategy implementations are loaded and executed
   - Trading signals are generated
   - Performance is tracked and stored

4. **Data Storage**:
   - Market data is stored in the database
   - Performance metrics are recorded
   - Experiment results are saved
