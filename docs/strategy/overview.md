# Strategy Framework Overview

This document provides a comprehensive overview of the DeepAlphaResearch strategy framework, designed for experienced developers who need high-quality reference documentation for implementing trading strategies.

## Table of Contents

1. [Strategy Execution Flow](#1-strategy-execution-flow)
2. [Signal-Based Architecture](#2-signal-based-architecture)
3. [Strategy Creation Process](#3-strategy-creation-process)
4. [API Reference](#4-api-reference)
5. [Strategy Loading and Discovery](#5-strategy-loading-and-discovery)
6. [Performance Considerations](#6-performance-considerations)
7. [Best Practices](#7-best-practices)

## 1. Strategy Execution Flow

Strategies in the DeepAlphaResearch framework operate in **cycles**. Each cycle represents a complete iteration through the strategy logic, from data processing to order execution.

### 1.1 Cycle Execution Steps

The strategy execution follows a well-defined sequence of steps, grouped into logical categories:

```mermaid
graph TD
    A[Start Cycle] --> B[Update Data]
    B --> C[Preprocess Data]
    C --> D[Update Rebalancing]
    D --> E[Apply Rebalancing]
    E --> F[Update Open Orders]
    F --> G[Apply Open Orders Guardrails]
    G --> H[Update PnL]
    H --> I[Apply PnL Guardrails]
    I --> J[Update Exposures]
    J --> K[Apply Exposure Guardrails]
    K --> L[Generate Signals]
    L --> M[Generate Orders]
    M --> N[Validate Orders]
    N --> O[Submit Orders]
    O --> P[Log Cycle]
    P --> Q[Cleanup]
    Q --> R[End Cycle]

    classDef dataFlow fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    classDef riskMgmt fill:#fff3e0,stroke:#e65100,stroke-width:2px
    classDef strategy fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    classDef execution fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px

    class A,B,C dataFlow
    class D,E,F,G,H,I,J,K riskMgmt
    class L strategy
    class M,N,O,P,Q,R execution
```

### 1.2 Execution Categories

The cycle execution is organized into four main categories:

#### Data Flow (Blue)
- **Update Data**: Replaces strategy data with latest market data
- **Preprocess Data**: Optional data preprocessing step

#### Risk Management (Orange)
- **Update Rebalancing**: Prepares portfolio rebalancing transfers
- **Apply Rebalancing**: Executes rebalancing operations
- **Update Open Orders**: Tracks current open orders
- **Apply Open Orders Guardrails**: Enforces maximum open orders limits
- **Update PnL**: Calculates current profit/loss
- **Apply PnL Guardrails**: Enforces take profit/stop loss rules
- **Update Exposures**: Calculates current asset exposures
- **Apply Exposure Guardrails**: Enforces maximum exposure limits

#### Strategy Logic (Purple)
- **Generate Signals**: Core strategy implementation (mandatory override)

#### Order Execution (Green)
- **Generate Orders**: Converts signals to orders
- **Validate Orders**: Validates orders before submission
- **Submit Orders**: Submits orders to trading manager
- **Log Cycle**: Records cycle execution metrics
- **Cleanup**: Resets temporary state variables

### 1.3 Hook Execution Order

The framework provides optional hooks that are called at specific points during the cycle execution:

```python
def run_cycle(self, data: MultiLevelMarketData) -> None:
    # Data processing hooks
    self.on_preprocess_data()
    self.on_update_rebalancing()
    self.on_update_open_orders()
    self.on_update_pnl()
    self.on_update_exposures()

    # Strategy logic
    self.generate_signals()  # Mandatory implementation

    # Order execution hooks
    self.on_generate_orders()
    self.on_validate_orders()
    self.on_submit_orders()
    self.on_log_cycle()
    self.on_cleanup()
```

### 1.4 Risk Management Process

The risk management system operates on a cycle-based logic with three main components:

#### 1.4.1 Exposure Management
- Tracks asset exposures across the portfolio
- Enforces maximum single asset exposure limits
- Generates automatic rebalancing orders when limits are exceeded

#### 1.4.2 Order Management
- Limits the maximum number of open orders
- Automatically cancels excess orders when limits are exceeded
- Manages order lifecycle and status tracking

#### 1.4.3 PnL Management
- Calculates realized and unrealized profit/loss
- Enforces individual position take profit and stop loss rules
- Generates automatic exit orders when thresholds are reached

### 1.5 Rebalancing Process

The rebalancing system maintains portfolio allocation through:

#### 1.5.1 Rebalancing Strategies
- **UNIFORM**: Distributes portfolio currency uniformly across exchanges
- **NONE**: Disables automatic rebalancing

#### 1.5.2 Rebalancing Configuration
- **rebalance_exchanges**: List of exchanges to rebalance on
- **rebalance_assets**: List of assets to rebalance
- **rebalancing_strategy_margin**: Threshold for rebalancing activation

## 2. Signal-Based Architecture

The framework uses a **signal-based architecture** where strategies generate `Signal` objects instead of managing orders directly. This design provides better separation of concerns and automatic order management.

### 2.1 Signal Class Structure

```python
class Signal:
    def __init__(
        self,
        pair: str,                    # Trading pair (e.g., 'BTC/USD')
        direction: OrderDirection,    # LONG or SHORT
        qty: float,                  # Quantity to trade
        exchange: str,               # Exchange name
        price: float = None,         # Optional price for limit orders
        order_creation_ts: int = None,  # Order creation timestamp
        order_time_in_force: OrderTIF = OrderTIF.GTC,  # Order TIF
        order_type: OrderType = OrderType.MARKET,      # Order type
    ):
```

### 2.2 Signal to Order Conversion

Signals are automatically converted to orders by the framework:

```python
def to_order(self) -> Order:
    """Convert the signal to an order."""
    return Order(
        pair=self.pair,
        direction=self.direction,
        price=self.price,
        qty=self.qty,
        exchange=self.exchange,
        time_in_force=self.order_time_in_force,
        order_type=self.order_type,
        creation_ts=self.order_creation_ts,
    )
```

### 2.3 Position Sizing in generate_signals()

Position sizing is handled within the `generate_signals()` method:

```python
def generate_signals(self) -> None:
    # Calculate position size (example: 1% of portfolio per position)
    market_prices = self.data.get_current_market_prices(
        portfolio_currency=self.trading_manager.portfolio.portfolio_currency
    )
    portfolio_value = self.trading_manager.portfolio.get_total_value(market_prices)
    position_size_percentage = 0.01  # 1% of portfolio per position
    position_value = portfolio_value * position_size_percentage
    qty = position_value / current_price

    # Create signal
    signal = Signal(
        pair=pair,
        direction=direction,
        price=current_price,
        qty=qty,
        exchange=exchange,
        order_creation_ts=current_timestamp,
    )
    self.signals.append(signal)
```

## 3. Strategy Creation Process

Creating a new strategy involves inheriting from the `BaseStrategy` class and implementing the required methods.

### 3.1 BaseStrategy Class

All strategies must inherit from `BaseStrategy`:

```python
from deepalpharesearch.strategy.strategy import BaseStrategy, BaseStrategyParameters

class MyStrategy(BaseStrategy):
    # Strategy implementation
    pass
```

### 3.2 BaseStrategyParameters Class

Strategy parameters are defined using Pydantic models that inherit from `BaseStrategyParameters`:

```python
from pydantic import Field, field_validator

class MyStrategyParameters(BaseStrategyParameters):
    # Required parameters specific to this strategy
    lookback_periods: int = Field(
        default=20,
        description="Number of periods to calculate the moving average"
    )
    threshold: float = Field(
        default=0.02,
        description="Signal generation threshold"
    )

    # Parameter validation
    @field_validator("lookback_periods")
    def check_lookback_periods(cls, v: int) -> int:
        if v < 2:
            raise ValueError("lookback_periods must be at least 2")
        return v
```

### 3.3 Parameter Validation

Use Pydantic field validators for parameter validation:

```python
@field_validator("threshold")
def check_threshold(cls, v: float) -> float:
    if not 0 < v < 1:
        raise ValueError("threshold must be between 0 and 1")
    return v
```

### 3.4 Strategy Implementation

The main implementation requires defining the `generate_signals()` method:

```python
class MyStrategy(BaseStrategy):
    parameters_model: ClassVar[Type[MyStrategyParameters]] = MyStrategyParameters
    version: str = "1.0.0"
    description: str = "My custom trading strategy"

    def generate_signals(self) -> None:
        """Main strategy logic implementation."""
        # Strategy implementation here
        pass
```

### 3.5 Data Access Patterns

Strategies access market data through the `self.data` object:

#### 3.5.1 Exchange-Pair Combinations
```python
# Get all available exchange-pair combinations
for exchange, pair in self.data.get_exchange_pair_combinations():
    # Process each combination
    pass
```

#### 3.5.2 Candle Data Access
```python
# Get current price (most recent candle)
timestamp, current_price = self.data.get_value_from_candle(
    exchange, pair, CandleFocus.CLOSE.value, index=-1
)

# Get historical price (N periods ago)
timestamp, historical_price = self.data.get_value_from_candle(
    exchange, pair, CandleFocus.CLOSE.value, index=-(lookback_periods + 1)
)
```

### 3.6 CandleFocus Enum

The `CandleFocus` enum specifies which candle element to access:

```python
class CandleFocus(Enum):
    OPEN = "open"      # Opening price
    HIGH = "high"      # Highest price
    LOW = "low"        # Lowest price
    CLOSE = "close"    # Closing price
    VOLUME = "volume"  # Trading volume
```

### 3.7 Error Handling Patterns

Implement proper error handling for insufficient data:

```python
def generate_signals(self) -> None:
    for exchange, pair in self.data.get_exchange_pair_combinations():
        try:
            # Attempt to get required data
            _, current_price = self.data.get_value_from_candle(
                exchange, pair, CandleFocus.CLOSE.value, index=-1
            )
            # Process data...

        except (IndexError, ValueError) as e:
            # Handle insufficient data
            self.logger.log(
                LogKey.STRATEGY_CUSTOM_WARNING,
                message=f"Insufficient data for {pair} on {exchange}: {e}",
            )
            continue
        except Exception as e:
            # Handle unexpected errors
            self.logger.log(
                LogKey.STRATEGY_CUSTOM_WARNING,
                message=f"Error processing {pair} on {exchange}: {e}",
            )
            continue
```

### 3.8 Available Hooks

The framework provides optional hooks for custom logic:

| Hook | Execution Order | Purpose |
|------|----------------|---------|
| `on_preprocess_data()` | After data preprocessing | Custom data preparation |
| `on_update_rebalancing()` | After rebalancing update | Custom rebalancing logic |
| `on_update_open_orders()` | After open orders update | Custom order management |
| `on_update_pnl()` | After PnL update | Custom PnL handling |
| `on_update_exposures()` | After exposure update | Custom exposure management |
| `on_generate_orders()` | After order generation | Custom order processing |
| `on_validate_orders()` | After order validation | Custom order validation |
| `on_submit_orders()` | After order submission | Custom submission logic |
| `on_log_cycle()` | After cycle logging | Custom logging |
| `on_cleanup()` | After cleanup | Custom cleanup logic |

### 3.9 LogKey Usage Patterns

Use appropriate LogKey constants for logging:

```python
from shared.logging.logs import LogKey

# Debug information
self.logger.log(
    LogKey.STRATEGY_CUSTOM_DEBUG,
    message="Processing signal generation"
)

# Informational messages
self.logger.log(
    LogKey.STRATEGY_CUSTOM_INFO,
    message=f"Generated {direction.value} signal for {pair}"
)

# Warning messages
self.logger.log(
    LogKey.STRATEGY_CUSTOM_WARNING,
    message=f"Insufficient data for {pair}"
)
```

## 4. API Reference

### 4.1 BaseStrategy Class

#### Constructor
```python
def __init__(self, portfolio: Portfolio, running_mode: RunningMode, **kwargs) -> None
```

#### Core Methods

##### run_cycle()
```python
def run_cycle(self, data: MultiLevelMarketData) -> None
```
Main method that executes a complete strategy cycle.

##### generate_signals()
```python
@abstractmethod
def generate_signals(self) -> None
```
**Mandatory override.** Implement your strategy logic here.

#### Data Access Methods

##### update_data()
```python
def update_data(self, data: MultiLevelMarketData) -> None
```
Replaces the strategy data with the latest market data.

##### preprocess_data()
```python
def preprocess_data(self) -> None
```
Optional data preprocessing step. Override for custom preprocessing.

#### Risk Management Methods

##### update_rebalancing()
```python
def update_rebalancing(self) -> None
```
Updates the rebalancing for the portfolio by preparing transfers.

##### apply_rebalancing()
```python
def apply_rebalancing(self) -> None
```
Applies the prepared rebalancing transfers.

##### update_open_orders()
```python
def update_open_orders(self) -> None
```
Updates the tracking of open orders.

##### apply_open_orders_guardrails()
```python
def apply_open_orders_guardrails(self) -> None
```
Applies open orders guardrails (maximum order limits).

##### update_pnl()
```python
def update_pnl(self) -> None
```
Updates profit/loss calculations.

##### apply_pnl_guardrails()
```python
def apply_pnl_guardrails(self) -> None
```
Applies PnL guardrails (take profit/stop loss).

##### update_exposures()
```python
def update_exposures(self) -> None
```
Updates asset exposure calculations.

##### apply_exposure_guardrails()
```python
def apply_exposure_guardrails(self) -> None
```
Applies exposure guardrails (maximum exposure limits).

#### Order Management Methods

##### generate_orders()
```python
def generate_orders(self) -> None
```
Converts signals to orders automatically.

##### validate_orders()
```python
def validate_orders(self) -> None
```
Validates orders before submission.

##### submit_orders()
```python
def submit_orders(self) -> None
```
Submits orders to the trading manager.

#### Utility Methods

##### log_cycle()
```python
def log_cycle(self) -> None
```
Logs cycle execution time and metrics.

##### cleanup()
```python
def cleanup(self) -> None
```
Cleans up temporary state variables after cycle completion.

### 4.2 BaseStrategyParameters Class

#### Common Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `individual_take_profit` | float | 0.2 | Individual position take profit percentage |
| `individual_stop_loss` | float | 0.2 | Individual position stop loss percentage |
| `max_single_exposure` | float | 0.2 | Max exposure to single asset |
| `max_open_orders` | int | 10 | Max number of open orders |
| `rebalance_exchanges` | list | ["binance"] | Exchanges to rebalance on |
| `rebalance_assets` | list | [] | Assets to rebalance |
| `rebalancing_strategy` | RebalancingStrategy | RebalancingStrategy.NONE | Rebalancing strategy |
| `rebalancing_strategy_margin` | float | 0.0 | Rebalancing activation margin |

### 4.3 MultiLevelMarketData Class

#### get_exchange_pair_combinations()
```python
def get_exchange_pair_combinations(self) -> List[Tuple[str, str]]
```
Returns all available exchange-pair combinations.

#### get_value_from_candle()
```python
def get_value_from_candle(
    self,
    exchange: str,
    pair: str,
    candle_focus: CandleFocus,
    index: int = -1
) -> Tuple[int, float]
```
Retrieves a specific value from a candle at the specified index.

#### get_current_market_prices()
```python
def get_current_market_prices(
    self,
    portfolio_currency: str,
    index: int = -1,
) -> Dict[str, float]
```
Gets current market prices for all tracked assets.

## 5. Strategy Loading and Discovery

### 5.1 Baked-in Strategies

Strategies can be "baked in" to the system by placing them in the `strategy/example_implementations` directory.

#### Directory Structure Requirements
```
deepalpharesearch/strategy/example_implementations/
├── strategy_name/
│   └── implementation.py
├── another_strategy/
│   └── implementation.py
└── ...
```

#### Implementation File Requirements
- Must be named `implementation.py`
- Must contain a class that inherits from `BaseStrategy`
- Must contain a parameters class that inherits from `BaseStrategyParameters`

### 5.2 Startup Process

The startup process automatically discovers and loads baked-in strategies:

1. **Discovery**: Scans `strategy/example_implementations` directory
2. **Loading**: Loads strategy classes using dynamic import
3. **Validation**: Validates strategy structure and parameters
4. **Metadata Generation**: Extracts strategy metadata
5. **Upload**: Uploads strategy code to object store
6. **Database Insertion**: Inserts strategy metadata into database

### 5.3 Backend API Integration

Strategies can also be added through the backend API:

#### Strategy Insertion Endpoint
```python
# POST /api/strategies/
{
    "raw_code": "strategy_python_code_here"
}
```

#### Strategy Loading Process
1. **Code Validation**: Validates Python syntax and structure
2. **Class Loading**: Dynamically loads strategy class
3. **Parameter Validation**: Validates strategy parameters
4. **Metadata Extraction**: Extracts strategy metadata
5. **Storage**: Stores code in object store and metadata in database

### 5.4 Strategy Validation

The system validates strategies during loading:

- **Syntax Validation**: Ensures valid Python syntax
- **Structure Validation**: Verifies inheritance from `BaseStrategy`
- **Parameter Validation**: Validates parameter definitions
- **Method Validation**: Ensures required methods are implemented

## 6. Performance Considerations

### 6.1 Signal Generation Performance

- **Data Access**: Use efficient data access patterns
- **Loop Optimization**: Minimize nested loops in signal generation
- **Memory Usage**: Avoid storing large intermediate data structures
- **Exception Handling**: Use try-catch blocks efficiently

### 6.2 Data Access Optimization

#### Efficient Patterns
```python
# Good: Single data access per pair
for exchange, pair in self.data.get_exchange_pair_combinations():
    try:
        _, current_price = self.data.get_value_from_candle(
            exchange, pair, CandleFocus.CLOSE.value, index=-1
        )
        # Process immediately
    except (IndexError, ValueError):
        continue
```

#### Inefficient Patterns
```python
# Bad: Multiple data accesses
for exchange, pair in self.data.get_exchange_pair_combinations():
    current_price = self.data.get_value_from_candle(...)
    historical_price = self.data.get_value_from_candle(...)
    volume = self.data.get_value_from_candle(...)
    # Multiple separate calls
```

### 6.3 Memory Usage Patterns

- **Signal Lists**: Clear signals list in cleanup()
- **Temporary Variables**: Avoid storing large temporary data
- **Data Caching**: Don't cache market data unnecessarily

### 6.4 Common Anti-patterns

#### ❌ Avoid These Patterns

1. **Direct Order Management**
```python
# Don't create orders directly
order = Order(...)  # Wrong approach
```

2. **Ignoring Error Handling**
```python
# Don't ignore data access errors
price = self.data.get_value_from_candle(...)  # May raise IndexError
```

3. **Inefficient Data Access**
```python
# Don't access data multiple times unnecessarily
for i in range(100):
    price = self.data.get_value_from_candle(..., index=-i)  # Inefficient
```

4. **Missing Parameter Validation**
```python
# Don't skip parameter validation
class MyParameters(BaseStrategyParameters):
    threshold: float = 0.5  # No validation
```

#### ✅ Use These Patterns

1. **Signal-Based Approach**
```python
# Create signals instead of orders
signal = Signal(pair=pair, direction=direction, qty=qty, exchange=exchange)
self.signals.append(signal)
```

2. **Proper Error Handling**
```python
try:
    _, price = self.data.get_value_from_candle(...)
except (IndexError, ValueError):
    self.logger.log(LogKey.STRATEGY_CUSTOM_WARNING, message="Insufficient data")
    continue
```

3. **Efficient Data Access**
```python
# Access data once and reuse
_, current_price = self.data.get_value_from_candle(..., index=-1)
_, historical_price = self.data.get_value_from_candle(..., index=-(periods + 1))
```

4. **Parameter Validation**
```python
@field_validator("threshold")
def check_threshold(cls, v: float) -> float:
    if not 0 < v < 1:
        raise ValueError("threshold must be between 0 and 1")
    return v
```

## 7. Best Practices

### 7.1 Strategy Design

1. **Single Responsibility**: Each strategy should have a clear, single purpose
2. **Parameter Validation**: Always validate strategy parameters
3. **Error Handling**: Implement comprehensive error handling
4. **Logging**: Use appropriate logging levels and messages
5. **Documentation**: Document strategy logic and parameters clearly

### 7.2 Code Organization

1. **Class Structure**: Follow the established inheritance pattern
2. **Method Naming**: Use descriptive method names
3. **Code Comments**: Comment complex logic and calculations
4. **Type Hints**: Use type hints for better code clarity

### 7.3 Testing Considerations

1. **Unit Tests**: Test individual strategy components
2. **Integration Tests**: Test strategy with real market data
3. **Edge Cases**: Test with insufficient data scenarios
4. **Performance Tests**: Monitor strategy execution time

### 7.4 Deployment Best Practices

1. **Version Control**: Use semantic versioning for strategies
2. **Configuration**: Use configuration files for parameters
3. **Monitoring**: Implement proper logging and monitoring
4. **Rollback**: Plan for strategy rollback scenarios

---

This documentation provides a comprehensive guide for implementing trading strategies in the DeepAlphaResearch framework. For additional examples and advanced usage patterns, refer to the example implementations in the `strategy/example_implementations` directory.
