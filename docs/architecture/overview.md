# DeepAlphaResearch.ai Architecture Overview

## Table of Contents
1. [High-Level System Architecture](#high-level-system-architecture)
2. [Component Overview](#component-overview)
3. [Trading Engine Architecture](#trading-engine-architecture)
4. [Backend API Architecture](#backend-api-architecture)
5. [Frontend Architecture](#frontend-architecture)
6. [Data Flow and Experiment Lifecycle](#data-flow-and-experiment-lifecycle)
7. [Infrastructure and Deployment](#infrastructure-and-deployment)

## High-Level System Architecture

DeepAlphaResearch.ai is a comprehensive algorithmic trading platform that enables users to develop, test, and deploy trading strategies through a web-based interface. The system follows a microservices architecture with clear separation of concerns.

```mermaid
graph TB
    subgraph "Frontend Layer"
        UI[Next.js Frontend<br/>Port 3000]
    end
    
    subgraph "API Layer"
        API[FastAPI Backend<br/>Port 8000]
    end
    
    subgraph "Processing Layer"
        TE[Trading Engine<br/>Python Service]
    end
    
    subgraph "Data Layer"
        PG[(PostgreSQL<br/>Port 5432)]
        RD[(Redis<br/>Port 6379)]
        MINIO[(MinIO<br/>Port 9000)]
    end
    
    UI -->|HTTP/REST| API
    API -->|Redis Pub/Sub| TE
    API -->|SQL| PG
    TE -->|SQL| PG
    TE -->|Object Storage| MINIO
    TE -->|Commands| RD
    API -->|Commands| RD
```

### Core Components

1. **Frontend (UI)**: Next.js-based web application providing user interface
2. **Backend API**: FastAPI service handling HTTP requests and business logic
3. **Trading Engine**: Core Python service executing trading strategies and backtesting
4. **PostgreSQL**: Primary database for structured data storage
5. **Redis**: Message broker for asynchronous communication
6. **MinIO**: Object storage for strategy code and trial logs

## Component Overview

### Trading Engine Architecture

The trading engine is the heart of the system, responsible for executing trading strategies and managing the backtesting process.

```mermaid
graph TD
    subgraph "Trading Engine Core"
        CM[Command Manager]
        EXP[Experiment Manager]
        TR[Trial Manager]
        SM[Strategy Manager]
    end
    
    subgraph "Trading Components"
        TM[Trading Manager]
        PM[Portfolio Manager]
        RM[Risk Manager]
        RB[Rebalancer]
    end
    
    subgraph "Data Management"
        MDH[Market Data Handler]
        SDH[Strategy Data Handler]
        TDH[Trial Data Handler]
        EDH[Experiment Data Handler]
    end
    
    CM --> EXP
    EXP --> TR
    TR --> SM
    SM --> TM
    TM --> PM
    TM --> RM
    TM --> RB
    
    TR --> MDH
    TR --> TDH
    EXP --> EDH
    SM --> SDH
```

#### Key Trading Engine Components

- **Command Manager**: Handles incoming Redis commands and routes them to appropriate handlers
- **Experiment Manager**: Orchestrates multi-trial experiments with different parameter combinations
- **Trial Manager**: Executes individual backtesting trials
- **Strategy Manager**: Loads and manages trading strategy instances
- **Trading Manager**: Handles order execution and portfolio operations
- **Portfolio Manager**: Manages account balances and positions
- **Risk Manager**: Implements risk controls and guardrails
- **Rebalancer**: Handles portfolio rebalancing operations

### Backend API Architecture

The FastAPI backend provides RESTful endpoints for the frontend and handles data persistence.

```mermaid
graph LR
    subgraph "API Endpoints"
        EXP_EP[Experiments API]
        STR_EP[Strategies API]
        TRIAL_EP[Trials API]
        MD_EP[Market Data API]
    end
    
    subgraph "Data Models"
        REQ[Request Models]
        RESP[Response Models]
    end
    
    subgraph "Services"
        PG_SVC[PostgreSQL Service]
        RD_SVC[Redis Service]
        MINIO_SVC[MinIO Service]
    end
    
    EXP_EP --> REQ
    EXP_EP --> RESP
    STR_EP --> REQ
    STR_EP --> RESP
    TRIAL_EP --> REQ
    TRIAL_EP --> RESP
    MD_EP --> REQ
    MD_EP --> RESP
    
    EXP_EP --> PG_SVC
    EXP_EP --> RD_SVC
    STR_EP --> PG_SVC
    STR_EP --> MINIO_SVC
    TRIAL_EP --> PG_SVC
    TRIAL_EP --> MINIO_SVC
    MD_EP --> PG_SVC
```

#### API Endpoints

- **Experiments API** (`/api/experiments/`): Create and manage trading experiments
- **Strategies API** (`/api/strategies/`): Manage trading strategies and their code
- **Trials API** (`/api/trials/`): Access trial results and performance data
- **Market Data API** (`/api/market_data/`): Query and manage market data

### Frontend Architecture

The frontend is built with Next.js and provides a modern, responsive interface for users.

```mermaid
graph TD
    subgraph "Pages"
        DASH[Dashboard]
        EXP[Experiment]
        STR[Strategy]
        EXPL[Explore]
    end
    
    subgraph "Components"
        EXP_LIST[Experiment List]
        EXP_FORM[Experiment Form]
        STR_LIST[Strategy List]
        OHLCV[OHLCV Data]
    end
    
    subgraph "Services"
        API_SVC[API Service]
        EXP_SVC[Experiment Service]
        STR_SVC[Strategy Service]
    end
    
    subgraph "Hooks"
        EXP_HOOK[useExperimentForm]
        EXP_LIST_HOOK[useExperiments]
        STR_HOOK[useStrategies]
        OHLCV_HOOK[useOHLCV]
    end
    
    DASH --> EXP_LIST
    EXP --> EXP_FORM
    STR --> STR_LIST
    EXPL --> OHLCV
    
    EXP_LIST --> EXP_LIST_HOOK
    EXP_FORM --> EXP_HOOK
    STR_LIST --> STR_HOOK
    OHLCV --> OHLCV_HOOK
    
    EXP_HOOK --> EXP_SVC
    EXP_LIST_HOOK --> EXP_SVC
    STR_HOOK --> STR_SVC
    OHLCV_HOOK --> API_SVC
```

## Data Flow and Experiment Lifecycle

### Complete Experiment Flow

The following diagram illustrates the complete flow from experiment creation to completion:

```mermaid
sequenceDiagram
    participant U as User
    participant UI as Frontend
    participant API as Backend API
    participant RD as Redis
    participant TE as Trading Engine
    participant PG as PostgreSQL
    participant MINIO as MinIO
    
    U->>UI: Create Experiment
    UI->>API: POST /api/experiments/
    API->>RD: Publish "create_experiment" command
    API->>UI: Return "experiment_creation_submitted"
    
    RD->>TE: Receive command
    TE->>TE: Create Experiment instance
    TE->>PG: Insert experiment record
    
    loop For each trial
        TE->>TE: Create Trial instance
        TE->>TE: Load strategy class
        TE->>TE: Initialize portfolio
        TE->>TE: Load market data
        
        loop For each backtesting cycle
            TE->>TE: Run strategy cycle
            TE->>TE: Generate signals
            TE->>TE: Execute orders
            TE->>TE: Update portfolio
            TE->>TE: Apply risk controls
        end
        
        TE->>TE: Calculate performance
        TE->>PG: Store trial results
        TE->>MINIO: Store trial logs
    end
    
    TE->>TE: Calculate benchmark performance
    TE->>PG: Update experiment status
    
    U->>UI: View Results
    UI->>API: GET /api/experiments/
    API->>PG: Query experiment data
    API->>UI: Return experiment list
    
    UI->>API: GET /api/trials/{experiment_id}
    API->>PG: Query trial data
    API->>UI: Return trial results
```

### Example Experiment Creation

Here's an example of creating an experiment via the REST API:

```bash
curl -X POST "http://localhost:8000/api/experiments/" \
  -H "Content-Type: application/json" \
  -d '{
    "number_of_trials": 3,
    "strategy_name": "ExampleStrategy",
    "strategy_version": "1.0.0",
    "strategy_parameters": {
      "param1": [0.1, 0.2, 0.3],
      "param2": [10, 20, 30]
    },
    "trading_eac": [["binance", "BTC"], ["binance", "ETH"]],
    "benchmark_eac": ["binance", "BTC"],
    "portfolio_currency": "USDT",
    "since": "2023-01-01T00:00:00Z",
    "until": "2023-12-31T23:59:59Z",
    "candle_interval": "1h",
    "initial_investment": {"binance": 10000.0},
    "backtesting_cycle_window": 3600000,
    "max_backtesting_cycles": 8760
  }'
```

### Strategy Execution Flow

```mermaid
graph TD
    subgraph "Strategy Cycle"
        A[Load Market Data] --> B[Preprocess Data]
        B --> C[Update Rebalancing]
        C --> D[Update Open Orders]
        D --> E[Update PnL]
        E --> F[Update Exposures]
        F --> G[Generate Signals]
        G --> H[Generate Orders]
        H --> I[Validate Orders]
        I --> J[Submit Orders]
        J --> K[Log Cycle]
        K --> L[Cleanup]
    end
    
    subgraph "Risk Management"
        RM1[PnL Guardrails]
        RM2[Exposure Guardrails]
        RM3[Open Orders Guardrails]
    end
    
    E --> RM1
    F --> RM2
    D --> RM3
    
    RM1 --> H
    RM2 --> H
    RM3 --> H
```

## Infrastructure and Deployment

### Docker Compose Architecture

The system is deployed using Docker Compose with the following services:

```mermaid
graph TB
    subgraph "Application Services"
        API_SVC[api:8000]
        UI_SVC[ui:3000]
        TE_SVC[trading_engine]
    end
    
    subgraph "Data Services"
        PG_SVC[postgres:5432]
        RD_SVC[redis:6379]
        MINIO_SVC[minio:9000/9001]
    end
    
    subgraph "External Dependencies"
        MARKET[Market Data APIs]
    end
    
    UI_SVC --> API_SVC
    API_SVC --> RD_SVC
    API_SVC --> PG_SVC
    TE_SVC --> RD_SVC
    TE_SVC --> PG_SVC
    TE_SVC --> MINIO_SVC
    TE_SVC --> MARKET
```

### Data Storage Strategy

- **PostgreSQL**: Stores structured data including experiments, trials, strategies metadata, and performance metrics
- **MinIO**: Stores unstructured data including strategy source code, trial logs, and traceback information
- **Redis**: Handles message queuing and caching for real-time communication

### Key Design Principles

1. **Separation of Concerns**: Clear boundaries between frontend, API, and trading engine
2. **Asynchronous Processing**: Redis-based command queuing for scalable experiment execution
3. **Data Persistence**: Comprehensive logging and result storage for analysis
4. **Modular Architecture**: Pluggable strategy system with standardized interfaces
5. **Risk Management**: Built-in risk controls and guardrails for safe strategy execution

## Technology Stack

### Backend
- **Python 3.x**: Core trading engine and API
- **FastAPI**: Modern, fast web framework for APIs
- **SQLAlchemy**: Database ORM
- **Redis**: Message broker and caching
- **PostgreSQL**: Primary database

### Frontend
- **Next.js 15**: React framework with App Router
- **TypeScript**: Type-safe development
- **Tailwind CSS**: Utility-first CSS framework
- **TanStack Query**: Data fetching and caching

### Infrastructure
- **Docker**: Containerization
- **Docker Compose**: Multi-service orchestration
- **MinIO**: S3-compatible object storage

This architecture provides a robust, scalable foundation for algorithmic trading research and development, enabling users to efficiently develop, test, and analyze trading strategies through a comprehensive web-based platform.
