# Trading Module Overview

The trading module is the execution backbone of the DeepAlphaResearch platform. It turns research ideas into simulated trades by orchestrating a pipeline of strategies, signals, risk management, and portfolio accounting -- all within the reproducible context of a trial. Eight core components, organised into decision, execution, and state layers, collaborate through each backtesting cycle: strategies emit signals, the trading manager converts them into risk-validated orders, and the portfolio records every fill and transfer. Every event along the way is persisted as a structured log entry, making it possible to reconstruct and analyse any trial after the fact. This document explains how these components fit together, walks through the order and transfer lifecycles, and catalogues every log key available for post-run inspection.

---

## 1. Core Components

The trading framework is organised into eight components that work together to turn research ideas into executable trades. They are grouped into three logical layers.

```mermaid
block-beta
  columns 3

  block:decision["Decision Layer"]:3
    STRAT["Strategy"]
    SIG["Signal"]
  end

  block:execution["Execution Layer"]:3
    TM["Trading Manager"]
    RISK["Risk Manager"]
    RB["Rebalancer"]
  end

  block:state["State Layer"]:3
    OB["Operation Books<br/>(Order Book + Transfer Book)"]
    PF["Portfolio"]
    TRIAL["Trial"]
  end

  style decision fill:#e8f4fd,stroke:#4a90d9
  style execution fill:#fdf2e8,stroke:#d99a4a
  style state fill:#e8fde8,stroke:#4ad94a
```

### 1.1 Strategy

- **Purpose**: Encapsulates research logic that generates trading signals.
- **Inputs**: Market data (OHLCV candles), portfolio state, risk manager state, configuration parameters.
- **Outputs**: A list of `Signal` objects representing desired trades.
- **Note**: Pure decision layer. Strategies extend `BaseStrategy` and implement the `generate_signals()` method. Optional hooks (`on_preprocess_data`, `on_update_pnl`, `on_log_cycle`, etc.) allow customising behaviour at each cycle step.

### 1.2 Signal

- **Purpose**: A structured trade recommendation emitted by a strategy.
- **Fields**: `pair` (e.g. BTC/USD), `side` (BUY/SELL), `qty`, `exchange`, `price` (optional), `order_type` (MARKET/LIMIT), `order_time_in_force` (GTC/day).
- **Downstream**: Each signal is converted into an `Order` via `signal.to_order()` and then validated by the Risk Manager.

### 1.3 Trial

- **Purpose**: A reproducible execution context that bundles configuration, data, strategy parameters, and results.
- **Lifecycle**: Initialised -> run (backtesting cycles) -> persist artefacts (logs, performance, operations) -> queryable.
- **Observability**: The primary unit for retrieving persisted logs and performance data.

### 1.4 Trading Manager

- **Purpose**: Orchestrates the translation of signals into executable orders and portfolio changes.
- **Responsibilities**:
  - Maintain two operation books: an **order book** and a **transfer book**.
  - Submit pending orders and transfers for execution.
  - Simulate execution (price, slippage, fees) in backtesting mode.
  - Apply fills and completed transfers to the Portfolio.

### 1.5 Risk Manager

- **Purpose**: Enforces risk constraints and generates guardrail orders when limits are breached.
- **Configurable limits**: `max_single_exposure`, `max_open_orders`, `individual_take_profit`, `individual_stop_loss`.
- **Actions**: Validate candidate orders (approve or discard), generate P&L guardrail orders (stop-loss / take-profit), generate exposure guardrail orders, and flag stale open orders for cancellation.

### 1.6 Operation Books

A single `OperationBook` class is used twice by the Trading Manager:

- **Order Book**: Tracks orders from intent through execution (pending -> submitted -> filled / canceled).
- **Transfer Book**: Tracks internal transfers of the portfolio currency between exchanges for rebalancing.

### 1.7 Portfolio

- **Purpose**: Single source of truth for positions, balances, and P&L.
- **Updates**: Only via recorded operations (fills and completed transfers). Deterministic evolution within a trial.
- **Queries**: Balances by asset/exchange, total portfolio value, per-asset exposures, open and closed positions.

### 1.8 Rebalancer

- **Purpose**: Generates transfers to keep the portfolio currency balanced across exchanges.
- **Strategies**: `UNIFORM` (equalise balances across configured exchanges) or `NONE` (no rebalancing).
- **Configuration**: Target exchanges, target assets, rebalancing strategy, margin threshold.

---

## 2. High-Level Architecture

```mermaid
flowchart LR
  MD[Market Data] --> STRAT[Strategy]
  STRAT --> SIG[Signal]
  SIG --> TM[Trading Manager]
  TM --> RISK[Risk Manager]
  RISK -->|validate / guardrail| TM
  TM --> RB[Rebalancer]
  RB -->|transfers| TB[Transfer Book]
  TM --> OB[Order Book]
  OB --> EX[Execution Venue]
  EX -->|fills| OB
  OB --> PF[Portfolio]
  TB --> PF
  PF --> PERF[Performance Metrics]

  subgraph Trial
    STRAT
    SIG
    TM
    RISK
    RB
    OB
    TB
    PF
    PERF
  end
```

Key flows:

- **Market data drives strategies** which emit signals.
- **Signals become orders** after risk validation; the Trading Manager places them.
- **Fills update the portfolio**; non-trade adjustments (rebalancing) flow through the Transfer Book.
- **All events are logged** under the active trial for later retrieval.

---

## 3. Strategy Cycle

Every backtesting (or live) cycle executes the following steps inside `BaseStrategy.run_cycle()`. This is the core orchestration loop.

```mermaid
flowchart TD
  START([Cycle Start]) --> UD[Update Data<br/>& Risk Manager State]
  UD --> ALLOC{First<br/>cycle?}
  ALLOC -->|Yes| IA[Apply Initial<br/>Assets Allocation]
  ALLOC -->|No| REBAL
  IA --> REBAL[Update & Apply<br/>Rebalancing Transfers]
  REBAL --> OO[Update Open Orders<br/>& Cancel Stale]
  OO --> PNL[Update P&L<br/>& Apply Guardrails]
  PNL --> EXP[Update Exposures<br/>& Apply Guardrails]
  EXP --> GS[Generate Signals<br/> — user-defined —]
  GS --> GO[Generate Orders<br/>from Signals]
  GO --> VO[Validate Orders<br/>via Risk Manager]
  VO --> SO[Submit Orders<br/>via Trading Manager]
  SO --> LOG[Log Cycle &<br/>Cleanup]
  LOG --> END([Cycle End])

  style GS fill:#fff3cd,stroke:#d4a017
```

Each step is a pair of **update** (compute) and **apply** (submit to Trading Manager) phases. The highlighted step, *Generate Signals*, is the only one that must be implemented by the strategy author; all other steps are handled by the framework.

---

## 4. Order Lifecycle

```mermaid
sequenceDiagram
  participant S as Strategy
  participant TM as Trading Manager
  participant R as Risk Manager
  participant OB as Order Book
  participant EX as Execution Venue
  participant PF as Portfolio

  S->>TM: Emit Signals
  TM->>TM: Convert Signals to Orders
  TM->>R: validate_orders(candidates)
  R-->>TM: Approved orders
  TM->>OB: Add pending orders
  TM->>OB: Submit (PENDING → SUBMITTED)
  OB->>EX: Submit orders
  alt Sufficient Funds
    EX-->>OB: Fill (SUBMITTED → FILLED)
    OB->>PF: Apply fill to positions & cash
  else Insufficient Funds
    EX-->>OB: Cancel (SUBMITTED → CANCELED)
    Note over OB: Logged as insufficient funds
  end
```

### 4.1 Operation Status Transitions

All trading operations (orders and transfers) follow the same state machine:

```mermaid
stateDiagram-v2
  [*] --> PENDING: created
  PENDING --> SUBMITTED: submit()
  SUBMITTED --> FILLED: mark_as_completed()
  SUBMITTED --> CANCELED: cancel()
  PENDING --> CANCELED: cancel()
```

- **PENDING** — Operation created, not yet sent for execution.
- **SUBMITTED** — Sent to the execution venue (or simulation engine).
- **FILLED** — Successfully executed; portfolio updated.
- **CANCELED** — Cancelled before completion (e.g. insufficient funds, stale order, risk breach).

---

## 5. Risk Management

The Risk Manager enforces four configurable limits and intervenes at multiple points during the strategy cycle.

```mermaid
flowchart LR
  subgraph Limits
    MSE[Max Single Exposure]
    MOO[Max Open Orders]
    TP[Take Profit %]
    SL[Stop Loss %]
  end

  subgraph Interventions
    VO[Validate Orders<br/>— approve or discard]
    PG[P&L Guardrails<br/>— stop-loss & take-profit orders]
    EG[Exposure Guardrails<br/>— reduce over-exposed positions]
    OC[Open Order Review<br/>— cancel stale orders]
  end

  MSE --> VO
  MSE --> EG
  MOO --> VO
  MOO --> OC
  TP --> PG
  SL --> PG
```

| Limit | Description | Intervention |
|---|---|---|
| `max_single_exposure` | Maximum portfolio fraction for any single asset | Validates new orders; generates sell orders to reduce over-exposed positions |
| `max_open_orders` | Maximum number of concurrently open orders | Validates new orders; flags excess open orders for cancellation |
| `individual_take_profit` | Unrealised P&L threshold (%) to lock in gains | Generates a sell order when a position exceeds the threshold |
| `individual_stop_loss` | Unrealised P&L threshold (%) to cut losses | Generates a sell order when a position breaches the threshold |

---

## 6. Rebalancing

The Rebalancer distributes the portfolio currency across exchanges so that the strategy has liquidity where it needs it.

```mermaid
flowchart TD
  RB[Rebalancer] -->|check balances| PF[Portfolio]
  PF -->|current balances per exchange| RB
  RB --> D{Strategy?}
  D -->|UNIFORM| UNI[Equalise balances<br/>across exchanges]
  D -->|NONE| SKIP[No transfers]
  UNI -->|List of Transfers| TM[Trading Manager]
  TM --> TB[Transfer Book]

  style SKIP fill:#f0f0f0,stroke:#999
```

| Strategy | Behaviour |
|---|---|
| `UNIFORM` | Compute the average balance across configured exchanges; generate transfers from above-average to below-average exchanges. A margin threshold prevents unnecessary small transfers. |
| `NONE` | Rebalancing is disabled. |

---

## 7. Operation Books

### 7.1 Order Book

- Records every order from intent to final state.
- Buckets: `pending_operations`, `submitted_operations`, `filled_operations`, `canceled_operations`.
- Enables full reconstruction of trading activity for a trial.

### 7.2 Transfer Book

- Records inter-exchange transfers triggered by the Rebalancer.
- Same bucket structure as the Order Book (pending / submitted / filled / canceled).
- Keeps accounting consistent with portfolio balances.

Both books use the same `OperationBook` class, parameterised by operation type.

---

## 8. Logging Keys

All trading events are persisted under a trial using the `LogKey` enum, enabling post-hoc analysis and UI visualisation. Log keys can be retrieved from the persisted logs of a trial by filtering on their key.

The tables below group every trading-related log key by category.

### 8.1 Trial Lifecycle

| Log Key | Level | Description |
|---|---|---|
| `TRIAL_START` | DEBUG | Trial execution begins |
| `TRIAL_START_CYCLE` | DEBUG | A new backtesting cycle starts (includes cycle number and timestamp) |
| `TRIAL_END_DATA_REACHED` | DEBUG | Market data exhausted; trial stopping |
| `TRIAL_COMPLETE` | DEBUG | Trial finished successfully |
| `TRIAL_ERROR` | ERROR | Trial failed with an error |

### 8.2 Strategy

| Log Key | Level | Description |
|---|---|---|
| `STRATEGY_INITIAL_ALLOCATION_ORDER_GENERATED` | INFO | Initial portfolio allocation order created (asset, exchange, qty, price) |
| `STRATEGY_CYCLE_EXECUTION_TIME` | DEBUG | Wall-clock time for the cycle |
| `STRATEGY_CUSTOM_DEBUG` | DEBUG | Custom debug message from the strategy |
| `STRATEGY_CUSTOM_INFO` | INFO | Custom info message from the strategy |
| `STRATEGY_CUSTOM_WARNING` | WARNING | Custom warning message from the strategy |
| `STRATEGY_CUSTOM_ERROR` | ERROR | Custom error message from the strategy |

### 8.3 Trading Manager — Orders

| Log Key | Level | Description |
|---|---|---|
| `TRADING_MANAGER_ORDER_SUBMITTED` | INFO | Order submitted for execution (type, side, qty, price, pair, exchange) |
| `TRADING_MANAGER_ORDER_FILLED` | INFO | Order filled (price, slippage, fee) |
| `TRADING_MANAGER_ORDER_CANCELED` | INFO | Order canceled |
| `TRADING_MANAGER_ORDER_INSUFFICIENT_FUNDS` | WARNING | Order failed due to insufficient balance |
| `TRADING_MANAGER_ORDER_NOT_IN_EXECUTION_TERRITORY` | DEBUG | Limit order not in execution territory; kept in order book |

### 8.4 Trading Manager — Transfers

| Log Key | Level | Description |
|---|---|---|
| `TRADING_MANAGER_TRANSFER_SUBMITTED` | INFO | Transfer submitted (qty, asset, from/to exchange) |
| `TRADING_MANAGER_TRANSFER_COMPLETED` | DEBUG | Transfer completed successfully |
| `TRADING_MANAGER_TRANSFER_INSUFFICIENT_FUNDS` | WARNING | Transfer failed due to insufficient balance |

### 8.5 Risk Manager

| Log Key | Level | Description |
|---|---|---|
| `RISK_MANAGER_PNL_GUARDRAIL_ORDER_GENERATED` | INFO | Stop-loss or take-profit guardrail order generated (pair, unrealised P&L %) |
| `RISK_MANAGER_EXPOSURE_GUARDRAIL_ORDERS_GENERATED` | INFO | Exposure guardrail orders generated to reduce over-exposed asset |

### 8.6 Rebalancer

| Log Key | Level | Description |
|---|---|---|
| `REBALANCER_NEW_TRANSFER` | INFO | New rebalancing transfer created (qty, asset, from/to exchange) |

### 8.7 Performance & Operations Metrics

| Log Key | Level | Description |
|---|---|---|
| `TRIAL_PERFORMANCE_METRICS` | DEBUG | Periodic snapshot: portfolio value, ROI, net profit |
| `TRIAL_OPERATIONS_METRICS` | DEBUG | Periodic snapshot: total filled orders, completed transfers, total fees paid |

### 8.8 Retrieving Logs

Logs are scoped by trial. To analyse a trial's activity:

1. Filter by **trial ID** to isolate the run.
2. Filter by **log key** (or key prefix such as `TRADING_MANAGER_*`) to focus on a category.
3. Sort by **timestamp** for chronological reconstruction.

---

## 9. Putting It All Together

```mermaid
flowchart TD
  T[Trial] -->|loads| S[Strategy + TradingManager + RiskManager + Rebalancer + Portfolio]
  S -->|for each cycle| CYCLE[run_cycle]
  CYCLE --> DATA[Update market data & risk state]
  DATA --> GUARD[Apply guardrails<br/>— P&L, exposures, open orders —]
  GUARD --> SIGNALS[Generate signals]
  SIGNALS --> ORDERS[Convert & validate orders]
  ORDERS --> EXEC[Submit & execute]
  EXEC --> UPDATE[Update portfolio & log]
  UPDATE -->|next cycle| CYCLE
  UPDATE -->|data exhausted| DONE[Persist artefacts & complete trial]
```

**End-to-end**: A Trial loads a Strategy and its dependencies. Each cycle feeds market data through the strategy, which emits signals. Signals become risk-validated orders, are executed, and the portfolio is updated. Guardrails fire automatically to enforce limits. Every event is logged under the trial for later retrieval and visualisation.
