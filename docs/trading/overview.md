## Trading Module Overview

This document provides a high-level overview of the trading module: how strategies generate signals, how orders and transfers are orchestrated by the trading manager, how the portfolio and positions evolve, how the rebalancer proposes transfers, and which logs are emitted during trials so they can be later retrieved.

### Components and Data Flow

- **strategy**: A strategy analyzes market data each cycle and decides which operations to request (orders to buy/sell). It owns a `trading_manager` used to stage and submit operations during `run_cycle`.

- **signal**: A signal is the strategy’s internal decision artifact that leads to creating trading operations (e.g., LONG/SHORT orders). Signals are translated by the strategy into concrete `Order` objects.

- **trial**: A trial runs a backtest over historical market data. Each iteration masks data up to the current timestamp, executes the strategy cycle, and snapshots performance. Trials also configure logging and persist logs and performance artifacts.

- **trading manager**: Central orchestrator that maintains two operation books and interfaces with the portfolio. It stages operations, submits them, simulates execution in backtests, and accounts for fills and transfers.

- **operation books (orderbook, transferbook)**: Two instances of an `OperationBook` track lifecycle of `TradingOperation`s by status: pending, submitted, filled, canceled. The orderbook stores `Order` operations; the transferbook stores `Transfer` operations.

- **portfolio**: Tracks balances per exchange in the portfolio currency, open/closed `Position`s per asset and exchange, and computes exposures and valuation using current market prices. It updates holdings and P&L when operations are filled.

- **rebalancer**: Computes transfers across exchanges to keep balances within a chosen rebalancing strategy (e.g., uniform distribution with a margin). It proposes `Transfer`s that the trading manager can then submit.

### Lifecycle at a Glance

1) A trial iterates through time, masking market data to the current timestamp.
2) The strategy consumes this data, generates signals, and creates `Order`s (and may request `Transfer`s).
3) The trading manager adds these operations to the appropriate operation book.
4) The trading manager submits pending operations and, in backtesting, simulates execution based on masked market data.
5) When an operation is filled or completed, the portfolio accounts for it: balances and positions are updated, and realized/unrealized P&L evolves.
6) Periodically, the rebalancer proposes `Transfer`s to realign balances across exchanges according to the configured strategy and margin.

### Key Classes and Responsibilities

- `TradingOperation`: Base class for operations with lifecycle state (`PENDING`, `SUBMITTED`, `FILLED`, `CANCELED`), timestamps, fees, and identifiers.
- `Order`: Trading operation with pair, direction (LONG/SHORT), type (MARKET/LIMIT), price (if LIMIT), and time-in-force.
- `Transfer`: Funds movement operation across exchanges for a given asset and quantity.
- `OperationBook`: State-indexed containers that support add/update and expose pending/submitted/filled/canceled sets.
- `Portfolio`: Maintains `Position`s and balances; applies fills to update quantities, average prices, and realized P&L; computes exposures and total value from market prices.
- `Rebalancer`: Chooses transfers to reduce balance deltas across exchanges under a chosen `RebalancingStrategy` and margin threshold.
- `TradingManager`: Adds/cancels operations, submits pending ones, simulates fills in backtesting, and logs significant events.
- `Trial`: Orchestrates the backtest loop, logging, performance snapshots, and persistence of logs and metrics.

### References in Code

```1:40:deepalpharesearch/trading/trading_operation.py
import uuid
from datetime import datetime
from abc import ABC

from deepalpharesearch.trading.exceptions import TradingOperationError
from deepalpharesearch.trading.enums import OperationStatus


class TradingOperation(ABC):
    """Base class for trading operations (orders, transfers, etc.)."""
    type = None

    def __init__(self, qty: float, creation_ts: int = None):
        self.id = uuid.uuid4().hex
        self.creation_ts = (
            creation_ts if creation_ts is not None else int(datetime.now().timestamp())
        )
        self.qty = qty
        self.status = OperationStatus.PENDING
        self.previous_status = None
        self.termination_ts = None
        self.fee = None
```

```1:24:deepalpharesearch/trading/operation_book.py
from typing import Dict

from deepalpharesearch.trading.enums import OperationStatus
from deepalpharesearch.trading.trading_operation import TradingOperation


class OperationBook:
    """Maintains a collection of operations (orders, transfers)
    in the various states.
    """

    def __init__(self) -> None:
        self._pending_operations: Dict[str, TradingOperation] = {}
        self._submitted_operations: Dict[str, TradingOperation] = {}
        self._filled_operations: Dict[str, TradingOperation] = {}
        self._canceled_operations: Dict[str, TradingOperation] = {}
```

```40:85:deepalpharesearch/trading/trading_manager.py
def __init__(self, portfolio: Portfolio, running_mode: RunningMode):
    logger = logging.getLogger(__name__)
    self.logger = EventLogger(logger)

    self.orderbook = OperationBook()
    self.transferbook = OperationBook()
    self.portfolio = portfolio
    self.running_mode = running_mode
    self.total_fees_paid = 0.0

def add_orders(self, orders: List[Order]) -> None:
    for order in orders:
        self.orderbook.add_operation(order)
```

```31:50:deepalpharesearch/trading/transfer.py
class Transfer(TradingOperation):
    """Transfer class."""
    type = OperationType.TRANSFER

    def __init__(self, asset: str, from_exchange: str, to_exchange: str, qty: float, creation_ts: int = None):
        super().__init__(qty=qty, creation_ts=creation_ts)
        self.asset = asset
        self.from_exchange = from_exchange
        self.to_exchange = to_exchange
```

```31:49:deepalpharesearch/trading/portfolio.py
class Portfolio:
    """Assets portfolio."""

    def __init__(self, initial_balances: Dict[str, float], portfolio_currency: str):
        self._open_positions = NestedDict()
        self._closed_positions = NestedDict()
        self.portfolio_currency = portfolio_currency
        self.portfolio_currency_balances = initial_balances
```

```27:55:deepalpharesearch/trading/rebalancer.py
class Rebalancer:
    """Rebalancer class."""
    def __init__(self) -> None:
        logger = logging.getLogger(__name__)
        self.logger = EventLogger(logger)
        self.rebalance_exchanges = []
        self.rebalance_assets = []
        self.rebalancing_strategy = None
        self.rebalancing_strategy_margin = 0.0
```

```154:186:deepalpharesearch/components/trial.py
for i in range(1, max_backtesting_cycles):
    current_timestamp = start_ts + i * backtesting_cycle_window
    self.logger.log(LogKey.TRIAL_START_ITERATION, iteration=i, current_timestamp=current_timestamp)
    current_timestamp = min(current_timestamp, self.complete_market_data.last_timestamp)
    masked_market_data = self.complete_market_data.mask(timestamp_to=current_timestamp)
    self.strategy.run_cycle(data=masked_market_data)
    self.performance.add_snapshot(
        portfolio_value=self.strategy.trading_manager.portfolio.get_total_value(
            market_prices=masked_market_data.get_current_market_prices(
                portfolio_currency=self.experiment_config["portfolio_currency"],
            )
        ),
        timestamp=current_timestamp,
        total_fees_paid=self.strategy.trading_manager.total_fees_paid,
    )
```

### Logging Keys and Retrieval

The system uses structured log keys to enable retrieval and analysis of persisted logs for a trial. These keys are defined in `shared/logging/logs.py` and are emitted through the `EventLogger` wrapper with contextual fields.

Key areas relevant to trading:

- Experiment and trial lifecycle: `EXPERIMENT_START`, `EXPERIMENT_SPAWN_TRIAL`, `EXPERIMENT_COMPLETE`, `TRIAL_START`, `TRIAL_START_ITERATION`, `TRIAL_END_DATA_REACHED`, `TRIAL_COMPLETE`.
- Trading manager events: `TRADING_MANAGER_ORDER_SUBMITTED`, `TRADING_MANAGER_ORDER_FILLED`, `TRADING_MANAGER_ORDER_CANCELED`, `TRADING_MANAGER_ORDER_INSUFFICIENT_FUNDS`, `TRADING_MANAGER_ORDER_NOT_IN_EXECUTION_TERRITORY`, `TRADING_MANAGER_TRANSFER_SUBMITTED`, `TRADING_MANAGER_TRANSFER_COMPLETED`, `TRADING_MANAGER_TRANSFER_INSUFFICIENT_FUNDS`.
- Risk management events: `RISK_MANAGER_PNL_GUARDRAIL_ORDER_GENERATED`, `RISK_MANAGER_EXPOSURE_GUARDRAIL_ORDERS_GENERATED`.
- Rebalancer events: `REBALANCER_NEW_TRANSFER`.

During a trial, logging is prepared and attached to the trial ID. After completion, trial logs are persisted to the object store via the `TrialDataHandler`. You can retrieve trial logs using the persisted object path pattern and filter entries by their `LogKey` to reconstruct a trial’s operation and decision timeline.

```1:20:shared/logging/logs.py
from enum import Enum
import logging


class LogKey(Enum):
    """All the keys that can be used to retrieve persisted logs."""
    EXPERIMENT_START = "EXPERIMENT_START"
    TRIAL_START = "TRIAL_START"
    TRIAL_START_ITERATION = "TRIAL_START_ITERATION"
    TRADING_MANAGER_ORDER_SUBMITTED = "TRADING_MANAGER_ORDER_SUBMITTED"
    TRADING_MANAGER_ORDER_FILLED = "TRADING_MANAGER_ORDER_FILLED"
    REBALANCER_NEW_TRANSFER = "REBALANCER_NEW_TRANSFER"
```

Retrieval note:
- Logs are written with messages prefixed by `[<LogKey>]` and can be filtered server-side or after download.
- Use the trial’s ID to locate its logs in the object store and correlate with performance snapshots for analysis.
