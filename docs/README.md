# DeepAlphaResearch.ai Architecture Documentation

## Overview

DeepAlphaResearch.ai is a sophisticated trading research platform that consists of three main components:

1. **API Service** (`/api`): A FastAPI-based REST API that serves as the frontend interface
2. **Trading Engine** (`/deepalpharesearch`): The core trading and research engine
3. **Shared Components** (`/shared`): Common utilities and models used across the platform

## Architecture Diagram

```mermaid
graph TD
    subgraph Frontend
        UI[Web Interface]
    end
    
    subgraph API[/api]
        FastAPI[FastAPI Server]
        DB[(Database)]
        Redis[(Redis PubSub)]
    end
    
    subgraph TradingEngine[/deepalpharesearch]
        CommandHandler[Command Handler]
        Components[Core Components]
        StrategyImpl[Strategy Implementations]
        Trading[Trading Components]
    end
    
    subgraph Shared[/shared]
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
  - `components/`: Core engine components and building blocks
  - `strategies_implementation/`: Trading strategy implementations
  - `trading/`: Trading execution logic
  - `strategy/`: Strategy framework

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

## Data Flow

1. **User Interaction**:
   - Users interact with the system through the web interface
   - UI components communicate with the API endpoints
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

## Getting Started

1. **Prerequisites**:
   - Docker and Docker Compose installed
   - Git repository cloned

2. **Running the Application**:
   ```bash
   # Build and start all services
   docker compose up --build
   ```

3. **Accessing the Services**:
   - Web Interface: `http://localhost:3000`
   - API documentation: `http://localhost:8000/docs`
   - Swagger UI: `http://localhost:8000/redoc` 