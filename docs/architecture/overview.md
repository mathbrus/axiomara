# DeepAlphaResearch.ai Architecture Overview

## Table of Contents
1. [High-Level Architecture](#high-level-architecture)
2. [Trading Engine](#trading-engine)
3. [Backend API](#backend-api)
4. [Frontend UI](#frontend-ui)
5. [Strategy Framework Flow](#strategy-framework-flow)
6. [Infrastructure Components](#infrastructure-components)
7. [Data Flow](#data-flow)

## High-Level Architecture

DeepAlphaResearch.ai is a comprehensive algorithmic trading research platform built with a microservices architecture. The system consists of three main components:

- **Trading Engine**: Core backtesting and strategy execution engine
- **Backend API**: FastAPI-based REST API for data management and experiment orchestration
- **Frontend UI**: Next.js-based web interface for user interaction

```mermaid
graph TB
    subgraph "Frontend Layer"
        UI[Next.js UI<br/>Port 3000]
    end
    
    subgraph "API Layer"
        API[FastAPI Backend<br/>Port 8000]
    end
    
    subgraph "Trading Engine"
        TE[Trading Engine<br/>Python Worker]
    end
    
    subgraph "Infrastructure"
        PG[(PostgreSQL<br/>Port 5432)]
        RD[(Redis<br/>Port 6379)]
        MINIO[(MinIO<br/>Port 9000)]
    end
    
    UI -->|HTTP/REST| API
    API -->|Redis Pub/Sub| TE
    API -->|SQL| PG
    API -->|S3 API| MINIO
    TE -->|SQL| PG
    TE -->|S3 API| MINIO
    TE -->|Pub/Sub| RD
    API -->|Pub/Sub| RD
```

## Trading Engine

The trading engine is the core component responsible for executing trading strategies and managing backtesting simulations. It operates as a background worker that listens for commands via Redis pub/sub.

### Key Components

#### 1. Strategy Framework
The strategy framework provides a standardized interface for implementing trading strategies:

- **BaseStrategy**: Abstract base class defining the strategy lifecycle
- **BaseStrategyParameters**: Pydantic model for strategy configuration
- **Strategy Execution Flow**: Standardized cycle-based execution

#### 2. Trading Module
Core trading functionality including:

- **TradingManager**: Manages orders, transfers, and execution
- **Portfolio**: Tracks balances and positions across exchanges
- **RiskManager**: Implements risk controls and guardrails
- **Rebalancer**: Handles portfolio rebalancing operations
- **Order Management**: Order creation, validation, and execution
- **Performance Tracking**: Real-time performance metrics

#### 3. Experiment Management
- **Experiment**: Orchestrates multiple trials with different parameters
- **Trial**: Executes individual backtesting runs
- **Data Management**: Handles market data loading and validation

```mermaid
graph TD
    subgraph "Strategy Framework"
        BS[BaseStrategy]
        BSP[BaseStrategyParameters]
        BS -->|inherits| S1[SimpleTrendStrategy]
        BS -->|inherits| S2[MomentumStrategy]
        BS -->|inherits| S3[MeanReversionStrategy]
    end
    
    subgraph "Trading Module"
        TM[TradingManager]
        P[Portfolio]
        RM[RiskManager]
        R[Rebalancer]
        O[Order Management]
        PERF[Performance]
    end
    
    subgraph "Experiment Management"
        EXP[Experiment]
        TRIAL[Trial]
        DM[Data Management]
    end
    
    BS --> TM
    TM --> P
    TM --> RM
    TM --> R
    TM --> O
    TM --> PERF
    
    EXP --> TRIAL
    TRIAL --> BS
    TRIAL --> DM
```

## Backend API

The backend API is built with FastAPI and provides REST endpoints for:

### API Endpoints

#### Experiments
- `POST /api/experiments/` - Create new experiments
- `GET /api/experiments/` - List all experiments
- `GET /api/experiments/metrics/benchmark/{experiment_id}` - Get benchmark metrics

#### Strategies
- `GET /api/strategies/` - List available strategies
- `GET /api/strategies/{name}/{version}` - Get strategy code
- `POST /api/strategies/` - Insert new strategy

#### Market Data
- `GET /api/market_data/` - List market data objects
- `GET /api/market_data/{id}` - Get specific market data
- `POST /api/market_data/` - Create market data object

#### Trials
- `GET /api/trials/{experiment_id}` - Get trial results
- `GET /api/trials/{trial_id}/performance` - Get trial performance
- `GET /api/trials/{trial_id}/logs` - Get trial logs

### Architecture Pattern
The API follows a clean architecture pattern with:
- **Endpoints**: Route handlers and request/response models
- **Request Models**: Pydantic models for input validation
- **Response Models**: Pydantic models for output serialization
- **Shared Infrastructure**: Database, Redis, and MinIO utilities

```mermaid
graph LR
    subgraph "API Layer"
        EP[Endpoints]
        RM[Request Models]
        RESM[Response Models]
    end
    
    subgraph "Shared Infrastructure"
        DB[(PostgreSQL)]
        REDIS[(Redis)]
        MINIO[(MinIO)]
    end
    
    EP --> RM
    EP --> RESM
    EP -->|SQL| DB
    EP -->|Pub/Sub| REDIS
    EP -->|S3 API| MINIO
```

## Frontend UI

The frontend is built with Next.js 15 and React 19, providing a modern web interface for:

### Main Pages
- **Dashboard**: Overview of experiments and trials
- **Strategy**: Strategy management and exploration
- **Explore**: Market data exploration and visualization

### Key Features
- **Responsive Design**: Tailwind CSS for modern UI
- **State Management**: React Query for server state
- **Type Safety**: TypeScript throughout
- **Component Architecture**: Reusable UI components

### Component Structure
```
ui/src/
├── app/                    # Next.js app router pages
├── components/            # Reusable UI components
│   ├── dashboard/        # Dashboard-specific components
│   ├── strategy/         # Strategy management components
│   ├── explore/          # Data exploration components
│   └── ui/               # Base UI components
├── hooks/                # Custom React hooks
├── services/             # API service layer
└── types/                # TypeScript type definitions
```

```mermaid
graph TD
    subgraph "Frontend Architecture"
        APP[Next.js App Router]
        PAGES[Pages]
        COMP[Components]
        HOOKS[Hooks]
        SERVICES[Services]
        TYPES[Types]
    end
    
    subgraph "Pages"
        DASH[Dashboard]
        STRAT[Strategy]
        EXPL[Explore]
    end
    
    subgraph "Components"
        UI[UI Components]
        DASH_COMP[Dashboard Components]
        STRAT_COMP[Strategy Components]
        EXPL_COMP[Explore Components]
    end
    
    APP --> PAGES
    PAGES --> DASH
    PAGES --> STRAT
    PAGES --> EXPL
    
    PAGES --> COMP
    COMP --> UI
    COMP --> DASH_COMP
    COMP --> STRAT_COMP
    COMP --> EXPL_COMP
    
    COMP --> HOOKS
    HOOKS --> SERVICES
    SERVICES --> TYPES
```

## Strategy Framework Flow

The strategy framework implements a sophisticated execution flow that ensures proper risk management and order handling:

### Strategy Execution Cycle

```mermaid
sequenceDiagram
    participant Trial
    participant Strategy
    participant RiskManager
    participant TradingManager
    participant Portfolio
    
    Trial->>Strategy: run_cycle(data)
    
    Note over Strategy: Data Update Phase
    Strategy->>Strategy: update_data(data)
    Strategy->>RiskManager: update_market_prices()
    
    Note over Strategy: Preprocessing Phase
    Strategy->>Strategy: preprocess_data()
    Strategy->>Strategy: on_preprocess_data()
    
    Note over Strategy: Rebalancing Phase
    Strategy->>Strategy: update_rebalancing()
    Strategy->>Strategy: apply_rebalancing()
    Strategy->>TradingManager: add_transfers()
    Strategy->>TradingManager: submit_all_pending_transfers()
    
    Note over Strategy: Risk Management Phase
    Strategy->>Strategy: update_open_orders()
    Strategy->>RiskManager: update_open_orders()
    Strategy->>Strategy: apply_open_orders_guardrails()
    
    Strategy->>Strategy: update_pnl()
    Strategy->>RiskManager: update_pnl()
    Strategy->>Strategy: apply_pnl_guardrails()
    
    Strategy->>Strategy: update_exposures()
    Strategy->>RiskManager: update_exposures()
    Strategy->>Strategy: apply_exposure_guardrails()
    
    Note over Strategy: Strategy Logic Phase
    Strategy->>Strategy: generate_signals()
    Strategy->>Strategy: generate_orders()
    Strategy->>Strategy: validate_orders()
    Strategy->>RiskManager: validate_orders()
    Strategy->>Strategy: submit_orders()
    Strategy->>TradingManager: add_orders()
    Strategy->>TradingManager: submit_all_pending_orders()
    
    Note over Strategy: Cleanup Phase
    Strategy->>Strategy: log_cycle()
    Strategy->>Strategy: cleanup()
```

### Key Phases

1. **Data Update**: Updates market data and risk manager with current prices
2. **Preprocessing**: Strategy-specific data preparation
3. **Rebalancing**: Portfolio rebalancing across exchanges
4. **Risk Management**: 
   - Open orders management
   - PnL guardrails
   - Exposure limits
5. **Strategy Logic**: Signal generation and order creation
6. **Order Validation**: Risk-based order validation
7. **Order Submission**: Order execution and portfolio updates
8. **Cleanup**: State reset and logging

### Trading Module Integration

The strategy framework leverages the trading module through several key components:

```mermaid
graph TB
    subgraph "Strategy Framework"
        BS[BaseStrategy]
        SIG[Signals]
        ORD[Orders]
    end
    
    subgraph "Trading Module"
        TM[TradingManager]
        OB[OperationBook]
        TB[TransferBook]
        P[Portfolio]
        RM[RiskManager]
        R[Rebalancer]
    end
    
    subgraph "Core Operations"
        O[Order]
        T[Transfer]
        POS[Position]
        PERF[Performance]
    end
    
    BS --> SIG
    SIG --> ORD
    ORD --> TM
    TM --> OB
    TM --> TB
    TM --> P
    TM --> RM
    TM --> R
    
    OB --> O
    TB --> T
    P --> POS
    P --> PERF
```

## Infrastructure Components

### Database (PostgreSQL)
- **Experiments**: Experiment metadata and configuration
- **Trials**: Trial results and performance data
- **Strategies**: Strategy metadata and versions
- **Market Data**: Market data object references
- **Performance**: Historical performance snapshots

### Redis
- **Pub/Sub**: Command communication between API and trading engine
- **Channel**: `engine_commands_channel` for command distribution

### MinIO (S3-Compatible Object Store)
- **Strategies**: Raw strategy code storage
- **Trial Logs**: Detailed execution logs
- **Market Data**: Large market data files

### Docker Compose Services
```mermaid
graph TB
    subgraph "Application Services"
        UI[UI :3000]
        API[API :8000]
        TE[Trading Engine]
    end
    
    subgraph "Infrastructure Services"
        PG[PostgreSQL :5432]
        RD[Redis :6379]
        MINIO[MinIO :9000/9001]
    end
    
    UI --> API
    API --> TE
    API --> PG
    API --> RD
    API --> MINIO
    TE --> PG
    TE --> RD
    TE --> MINIO
```

## Data Flow

### Experiment Creation Flow
```mermaid
sequenceDiagram
    participant User
    participant UI
    participant API
    participant Redis
    participant TradingEngine
    participant DB
    participant MinIO
    
    User->>UI: Create Experiment
    UI->>API: POST /api/experiments/
    API->>Redis: publish_command("create_experiment")
    API->>User: {"status": "experiment_creation_submitted"}
    
    TradingEngine->>Redis: subscribe_to_commands()
    Redis->>TradingEngine: command message
    TradingEngine->>TradingEngine: create_experiment()
    TradingEngine->>DB: insert_experiment()
    
    loop For each trial
        TradingEngine->>TradingEngine: _run_trial()
        TradingEngine->>DB: insert_trial()
        TradingEngine->>TradingEngine: load_strategy()
        TradingEngine->>TradingEngine: run backtesting cycles
        TradingEngine->>DB: persist_performance_data()
        TradingEngine->>MinIO: persist_trial_logs()
    end
    
    TradingEngine->>DB: complete_experiment()
```

### Strategy Execution Flow
```mermaid
sequenceDiagram
    participant Trial
    participant Strategy
    participant Data
    participant RiskManager
    participant TradingManager
    participant Portfolio
    
    Trial->>Strategy: run_cycle(masked_data)
    
    Strategy->>Data: get_current_market_prices()
    Strategy->>RiskManager: update_market_prices()
    
    Strategy->>Strategy: generate_signals()
    Strategy->>Strategy: generate_orders()
    Strategy->>RiskManager: validate_orders()
    Strategy->>TradingManager: add_orders()
    Strategy->>TradingManager: submit_all_pending_orders()
    
    TradingManager->>Portfolio: account_for_filled_operation()
    TradingManager->>Portfolio: update_balances()
    
    Strategy->>Strategy: log_cycle()
    Strategy->>Strategy: cleanup()
```

This architecture provides a robust, scalable platform for algorithmic trading research with clear separation of concerns, comprehensive risk management, and modern web-based user interface.
