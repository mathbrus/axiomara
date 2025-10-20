## Strategy Framework Overview

This document explains how strategies run in DeepAlphaResearch, how to implement new ones, and how they are added to the platform. It is targeted at technical readers familiar with Python and trading systems.

### High-level flow

Strategies run in discrete cycles. Each cycle consumes the latest market data snapshot, updates portfolio state and guardrails, generates orders, and submits them. The framework calls a series of base methods and exposes matching hooks (`on_xxx`) you can optionally override.

```mermaid
flowchart TD
    A[Start cycle] --> B[update_data]
    B --> C[preprocess_data]
    C --> C1[on_preprocess_data]
    C1 --> D[update_rebalancing]
    D --> D1[on_update_rebalancing]
    D1 --> E[apply_rebalancing]
    E --> F[update_open_orders]
    F --> F1[on_update_open_orders]
    F1 --> G[apply_open_orders_guardrails]
    G --> H[update_pnl]
    H --> H1[on_update_pnl]
    H1 --> I[apply_pnl_guardrails]
    I --> J[update_exposures]
    J --> J1[on_update_exposures]
    J1 --> K[apply_exposure_guardrails]
    K --> L[generate_signals (abstract)]
    L --> M[generate_orders]
    M --> M1[on_generate_orders]
    M1 --> N[validate_orders]
    N --> N1[on_validate_orders]
    N1 --> O[submit_orders]
    O --> O1[on_submit_orders]
    O1 --> P[log_cycle]
    P --> P1[on_log_cycle]
    P1 --> Q[cleanup]
    Q --> Q1[on_cleanup]
    Q1 --> R[End cycle]
```

### Core classes and responsibilities

- `deepalpharesearch/strategy/strategy.py`
  - `BaseStrategyParameters`: Validated inputs (Pydantic) for risk and rebalancing defaults: `individual_take_profit`, `individual_stop_loss`, `max_single_exposure`, `max_open_orders`, `rebalance_exchanges`, `rebalance_assets`, `rebalancing_strategy`, `rebalancing_strategy_margin`.
  - `BaseStrategy`: The lifecycle and hooks, creation of `TradingManager`, `RiskManager`, and `Rebalancer`.
- `deepalpharesearch/trading/trading_manager.py`: Adds, submits, simulates execution of orders/transfers, updates portfolio, logs trading events.
- `deepalpharesearch/trading/risk_manager.py`: Pre-trade guardrails: PnL, exposure, open orders, and order validation against `max_open_orders`.
- `deepalpharesearch/trading/rebalancer.py`: Portfolio currency rebalancing across exchanges based on `RebalancingStrategy` and margin.
- `deepalpharesearch/trading/enums.py`: `RunningMode`, `RebalancingStrategy`, order types, etc.

### Cycle steps in detail (with method mapping)

- Data ingest
  - `update_data(data)`: Persist snapshot, propagate latest timestamp and prices to `RiskManager`.
  - `preprocess_data()` ➜ `on_preprocess_data()`: Optional data shaping before any decisions.

- Rebalancing
  - `update_rebalancing()`: Compute transfers via `Rebalancer` if multiple exchanges are in scope.
  - `on_update_rebalancing()` (hook): Customize/override transfer planning.
  - `apply_rebalancing()`: Add and submit transfers (immediate in live; simulated in backtesting).

- Open orders guardrails
  - `update_open_orders()`: Ask `RiskManager.update_open_orders` for orders to cancel.
  - `on_update_open_orders()` (hook): Adjust cancel list.
  - `apply_open_orders_guardrails()`: Cancel orders and clear temporary state.

- PnL guardrails
  - `update_pnl()`: Ask `RiskManager.update_pnl` for forced close orders based on per-position thresholds (`individual_take_profit`/`individual_stop_loss`).
  - `on_update_pnl()` (hook): Adjust forced close candidates.
  - `apply_pnl_guardrails()`: Add and submit these orders.

- Exposure guardrails
  - `update_exposures()`: `RiskManager.update_exposures` computes sell downs to keep each asset under `max_single_exposure`.
  - `on_update_exposures()` (hook): Adjust exposure remediation.
  - `apply_exposure_guardrails()`: Add and submit exposure remediation orders.

- Strategy logic and execution
  - `generate_signals()` (abstract): Your core alpha logic. Populate `self.signals`.
  - `generate_orders()`: Convert signals to candidate `Order`s in `self.candidates_orders`.
  - `on_generate_orders()` (hook): Adjust/enrich candidate orders.
  - `validate_orders()`: `RiskManager.validate_orders` caps to `max_open_orders` and enforces other rules.
  - `on_validate_orders()` (hook): Optionally intervene.
  - `submit_orders()`: Add validated orders to `TradingManager` and submit; simulate in backtesting.
  - `on_submit_orders()` (hook): Post-submit logic.

- Observability and cleanup
  - `log_cycle()` ➜ emits `LogKey.STRATEGY_CYCLE_EXECUTION_TIME`.
  - `on_log_cycle()` (hook): Extra logging/metrics.
  - `cleanup()` and `on_cleanup()`: Reset per-cycle temporary lists and state.

### Hooks reference

All hooks are optional; override only what you need.

- `on_preprocess_data()`
- `on_update_rebalancing()`
- `on_update_open_orders()`
- `on_update_pnl()`
- `on_update_exposures()`
- `on_generate_orders()`
- `on_validate_orders()`
- `on_submit_orders()`
- `on_log_cycle()`
- `on_cleanup()`

### Risk management

`RiskManager` enforces guardrails before strategy orders are placed:

- PnL thresholds per position: forced close orders if unrealized PnL breaches `individual_take_profit` or `individual_stop_loss`.
- Exposure limits: trims positions to keep any single asset within `max_single_exposure` at current prices.
- Open orders hygiene: optional cancellations (e.g., stale orders); configurable via `RiskManager` fields.
- Order validation: caps the number of simultaneous candidate orders to `max_open_orders`.

Relevant log keys: `RISK_MANAGER_PNL_GUARDRAIL_ORDER_GENERATED`, `RISK_MANAGER_EXPOSURE_GUARDRAIL_ORDERS_GENERATED`.

### Rebalancing

`Rebalancer` computes inter-exchange transfers to achieve the target distribution across `rebalance_exchanges` for the selected `rebalance_assets`:

- Strategy: `RebalancingStrategy.UNIFORM` or `RebalancingStrategy.NONE`.
- Margin: `rebalancing_strategy_margin` is the threshold percentage deviation above which transfers are generated.
- Transfers are added and submitted within the cycle, with execution simulated in backtesting.

Relevant log key: `REBALANCER_NEW_TRANSFER`.

### Implementing a new strategy

1) Inherit from `BaseStrategy` and define a parameters model if needed

```python
from deepalpharesearch.strategy.strategy import BaseStrategy, BaseStrategyParameters

class MyStrategyParameters(BaseStrategyParameters):
    my_threshold: float = 0.01

class MyStrategy(BaseStrategy):
    parameters_model = MyStrategyParameters
    version = "1.0.0"
    description = "Example strategy using a threshold signal."

    def generate_signals(self) -> None:
        # populate self.signals based on self.data
        # e.g., compute indicators and append signal objects with to_order()
        pass

    # Optionally override any on_xxx hooks to customize behavior
    def on_generate_orders(self) -> None:
        # adjust self.candidates_orders if needed
        pass
```

2) Main responsibilities

- Define `generate_signals()` to produce actionable signals for this cycle.
- Optionally override hooks to customize preprocessing, risk adjustments, order generation/validation, or logging.
- Ensure signals can be converted to `Order`s via `signal.to_order()`.

3) Where to place the code

- Baked-in strategies: `deepalpharesearch/strategy/example_implementations/` (see `simple_trend_strategy`).
- External insertion: via backend endpoint (see below) to register/upload code to object storage + database.

### Logging from strategies

Use the `EventLogger` available in `BaseStrategy` via `self.logger`. To log custom events:

```python
from shared.logging.logs import LogKey

self.logger.log(LogKey.STRATEGY_CUSTOM_DEBUG, message="My debug detail", extra_field=123)
self.logger.log(LogKey.STRATEGY_CUSTOM_INFO, message="Info message")
self.logger.log(LogKey.STRATEGY_CUSTOM_WARNING, message="Careful!")
self.logger.log(LogKey.STRATEGY_CUSTOM_ERROR, message="Something went wrong")
```

Built-in strategy log keys include:

- `STRATEGY_CYCLE_EXECUTION_TIME`
- `STRATEGY_CUSTOM_DEBUG`, `STRATEGY_CUSTOM_INFO`, `STRATEGY_CUSTOM_WARNING`, `STRATEGY_CUSTOM_ERROR`

### Adding strategies to the platform

- Baked-in: place implementation under `deepalpharesearch/strategy/example_implementations/` and expose it through your orchestration or experiments.

- Via API (object store + DB):
  - List available strategies
    - GET `/api/strategies/`
  - Retrieve raw code
    - GET `/api/strategies/{strategy_name}/{strategy_version}`
  - Insert strategy (submit code to be processed)
    - POST `/api/strategies/` with body matching `api/strategies/requests_models.py:StrategyConfig`

Example requests:

```bash
curl -s http://localhost:8000/api/strategies/

curl -s http://localhost:8000/api/strategies/my_strategy/1.0.0

curl -X POST http://localhost:8000/api/strategies/ \
  -H 'Content-Type: application/json' \
  -d '{
        "name": "my_strategy",
        "version": "1.0.0",
        "code": "... base64 or raw python code ..."
      }'
```

### Enums you will use

- Running modes: `RunningMode.BACKTESTING` and `RunningMode.LIVE`.
- Rebalancing strategies: `RebalancingStrategy.UNIFORM`, `RebalancingStrategy.NONE`.
- Orders: `OrderType`, `OrderDirection`, `OperationStatus`.

### Notes and best practices

- Keep `generate_signals()` deterministic for backtests with identical inputs.
- Prefer using hooks to add bespoke behavior rather than rewriting base steps.
- Leverage logging keys for observability and to integrate with stored logs.
- When using multiple exchanges, configure rebalancing assets and margin appropriately to avoid excessive micro-transfers.
