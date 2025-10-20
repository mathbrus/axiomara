## 1. Trading Module Overview

This document provides a concise, high-signal overview of the trading module. It explains how core pieces fit together, the typical lifecycle of orders and positions, and how logs are structured so they can be consumed from persisted trial runs.

The audience is technical: strategy researchers, engineers, and system operators. When in doubt, diagrams come first.

## 2. Core Concepts and Responsibilities

### 2.1 Strategy
- **Purpose**: Encapsulates research logic that generates trading intents.
- **Inputs**: Market data, portfolio state, risk signals, configuration/parameters.
- **Outputs**: Signals with desired exposures or discrete order intents.
- **Notes**: Pure decision layer; should avoid broker/exchange coupling.

### 2.2 Signal
- **Purpose**: A structured recommendation emitted by a strategy.
- **Examples**: Target weights per asset, long/short entry/exit, confidence scores, sizing hints.
- **Downstream**: Consumed by the Trading Manager and Risk Manager to derive executable operations.

### 2.3 Trial
- **Purpose**: A reproducible execution context bundling configuration, data sources, strategy parameters, and results.
- **Lifecycle**: Initialized → run (backtest/sim/paper/live) → persist artifacts (logs, performance, orders) → archived/queryable.
- **Observability**: Primary unit for retrieving persisted logs and performance data.

### 2.4 Trading Manager
- **Purpose**: Orchestrates the translation of signals into executable orders and portfolio changes.
- **Responsibilities**:
  - Route signals through Risk Manager.
  - Maintain and reconcile Operation Books.
  - Coordinate Rebalancer to achieve target exposures.
  - Apply fills to the Portfolio and produce consistent state transitions.

### 2.5 Risk Manager
- **Purpose**: Enforces pre-trade and post-trade constraints.
- **Checks**: Leverage, max position/sector limits, concentration, liquidity, order throttles, kill-switches.
- **Outcomes**: Approve, amend (resize/clip), or reject operations.

### 2.6 Operation Books
- **Order Book**: Tracks the lifecycle of orders from intent → placed → partially filled → filled/canceled/rejected.
- **Transfer Book**: Tracks internal accounting transfers (cash moves, fees, funding, realized P&L allocations) that are not exchange orders but affect portfolio state.

### 2.7 Portfolio
- **Purpose**: Single source of truth for positions, cash, valuations, exposures, and P&L.
- **Updates**: Only via approved, recorded operations (fills/transfers). Deterministic evolution across a trial.

### 2.8 Rebalancer
- **Purpose**: Converts target exposures (from signals) into concrete order sets, accounting for current positions, liquidity, and constraints.
- **Strategies**: Proportional scaling, threshold-based updates, TWAP/VWAP style slicing.

## 3. High-Level Architecture

```mermaid
flowchart LR
  MD[Market Data] --> STRAT[Strategy]
  STRAT --> SIG[Signal]
  SIG --> TM[Trading Manager]
  TM --> RISK[Risk Manager]
  RISK -->|approve/amend/reject| TM
  TM --> RB[Rebalancer]
  RB --> OB[Order Book]
  OB --> EX[Execution Venue]
  EX --> OB
  OB --> PF[Portfolio]
  TM --> TB[Transfer Book]
  TB --> PF
  PF --> METRICS[Performance & Metrics]
  subgraph Trial
    STRAT
    SIG
    TM
    RISK
    RB
    OB
    TB
    PF
    METRICS
  end
```

Key flows:
- Market data drives strategies → signals.
- Signals pass risk checks; approved intents become orders via rebalancing.
- Fills update the portfolio; non-trade adjustments go through the transfer book.
- All events are logged under the active trial.

## 4. Order Lifecycle

```mermaid
sequenceDiagram
  participant S as Strategy
  participant TM as Trading Manager
  participant R as Risk Manager
  participant RB as Rebalancer
  participant OB as Order Book
  participant EX as Execution Venue
  participant PF as Portfolio

  S->>TM: Emit Signal (targets/intents)
  TM->>R: Pre-trade checks (limits, exposure, liquidity)
  R-->>TM: Decision (approve/amend/reject)
  alt Approved or Amended
    TM->>RB: Build order set to reach targets
    RB-->>TM: Proposed orders
    TM->>OB: Record and place orders
    OB->>EX: Submit orders
    EX-->>OB: Fills/acks/rejects
    OB->>PF: Apply fills to positions and cash
    PF-->>TM: Updated portfolio snapshot
  else Rejected
    TM-->>S: Rejection reason (optional feedback)
  end
```

States tracked in the Order Book:
- created → placed → acknowledged → partially_filled → filled | canceled | rejected

## 5. Portfolio State Model

```mermaid
stateDiagram-v2
  [*] --> Clean
  Clean --> Active: first fill or transfer
  Active --> Active: subsequent fills/transfers
  Active --> Flat: all positions closed
  Flat --> Active: new fills/transfers
```

Portfolio invariants:
- Positions and cash are only mutated by recorded operations (fills, transfers, fees).
- Snapshots are time-ordered and reproducible within a trial.

## 6. Risk Management Layers

- **Pre-trade**: incoming signals/intents gated by risk limits before any order placement.
- **In-trade**: dynamic throttling, cancel/replace on adverse moves, venue risk feedback.
- **Post-trade**: exposure verification, concentration and VaR budget conformity, kill-switch criteria.

Typical checks:
- Notional caps by asset/sector/portfolio
- Max order size and participation rate
- Leverage and margin thresholds
- Illiquidity and volatility guards

## 7. Rebalancing Strategies

- **Direct target sizing**: Immediate orders to reach exact target weights.
- **Threshold rebalancing**: Only act when deviation exceeds bands.
- **Time-slicing (TWAP/VWAP)**: Spread execution to reduce market impact.
- **Liquidity-aware scaling**: Clip sizes by volume/ADV and risk results.

## 8. Operation Books

### 8.1 Order Book
- Records order intents, routing details, venue responses, and fills.
- Enables full reconstruction of trading activity for a trial.

### 8.2 Transfer Book
- Records non-trade adjustments: deposits/withdrawals, fees, funding, internal reallocations.
- Keeps accounting consistent with portfolio snapshots.

## 9. Logging Model and Keys

All trading events are persisted under a trial, enabling post-hoc analysis and UI visualization. The following categories help navigate logs efficiently.

- **trial**: creation, configuration hash, start/stop times, status.
- **signals**: incoming signals, metadata, derived targets.
- **risk**: rule evaluations, decisions (approve/amend/reject), reasons, caps applied.
- **orders**: intents, placements, acknowledgements, cancels, rejects.
- **execution**: fills, slippage, venue latencies, error codes.
- **portfolio**: positions, cash, valuations, exposure deltas, realized/unrealized P&L.
- **rebalancing**: chosen method, computed diffs, clipping and slicing decisions.
- **transfers**: cash/fee/funding events and impacts.
- **performance**: returns, drawdowns, turnover, costs, risk metrics.
- **system**: heartbeats, backoffs, retries, exceptions.

### 9.1 Example Log Schema Fragments

```json
{
  "trial_id": "<uuid>",
  "ts": "2025-01-02T10:30:45.123Z",
  "category": "orders",
  "event": "placed",
  "order_id": "<uuid>",
  "symbol": "AAPL",
  "side": "buy",
  "qty": 100,
  "price_limit": 195.5,
  "meta": { "source": "rebalancer", "strategy": "mean_reversion" }
}
```

```json
{
  "trial_id": "<uuid>",
  "ts": "2025-01-02T10:31:02.007Z",
  "category": "execution",
  "event": "fill",
  "order_id": "<uuid>",
  "fill_id": "<uuid>",
  "symbol": "AAPL",
  "side": "buy",
  "qty": 40,
  "price": 195.6,
  "latency_ms": 87
}
```

```json
{
  "trial_id": "<uuid>",
  "ts": "2025-01-02T10:31:02.011Z",
  "category": "portfolio",
  "event": "snapshot",
  "positions": { "AAPL": { "qty": 40, "avg_cost": 195.6 } },
  "cash": 1000000.00,
  "unrealized_pnl": 0.0,
  "realized_pnl": 0.0,
  "exposures": { "equity": 0.25 },
  "nav": 1000100.00
}
```

### 9.2 Common Keys by Category

- **trial**: trial_id, run_mode, config_hash, started_at, ended_at, status
- **signals**: signal_id, source_strategy, targets, confidence, lookback, features
- **risk**: rule_id, rule_name, result, limits, reason, adjustments
- **orders**: order_id, symbol, side, type, qty, price, tif, status
- **execution**: order_id, fill_id, qty, price, venue, latency_ms, slippage_bps
- **portfolio**: positions, cash, exposures, nav, realized_pnl, unrealized_pnl
- **rebalancing**: method, target_vs_current, clips, slices, schedule
- **transfers**: transfer_id, kind, amount, currency, fee, reason
- **performance**: period, return, drawdown, turnover, cost_bps, sharpe
- **system**: heartbeat_ts, component, level, message, exception

Retrieval: fetch logs scoped by `trial_id`, filter by `category`, then sort by `ts`. The UI can map categories to dedicated panels for drill-down.

## 10. Putting It All Together

End-to-end flow: strategies emit signals → risk gates intents → rebalancer turns targets into executable orders → execution returns fills → portfolio updates via operation books → performance and logs are persisted under the trial for analysis and visualization.

This layering yields testable components, reproducible trials, and transparent auditing.
