from pathlib import Path


CODEBASE_DIR = Path("/app/codebase")


def load_codebase_context() -> str:
    """Load relevant codebase files to include in LLM context.

    Returns
    -------
        Formatted string containing codebase context with code blocks

    """
    context_parts = []

    # Base strategy and parameters
    strategy_file = CODEBASE_DIR / "deepalpharesearch" / "strategy" / "strategy.py"
    context_parts.append(
        f"## BaseStrategy and BaseStrategyParameters\n```python\n{strategy_file.read_text()}\n```"
    )

    # Trading modules
    order_file = CODEBASE_DIR / "deepalpharesearch" / "trading" / "order.py"
    context_parts.append(
        f"## Order Classes\n```python\n{order_file.read_text()}\n```"
    )

    signal_file = CODEBASE_DIR / "deepalpharesearch" / "trading" / "signal.py"
    context_parts.append(
        f"## Signal Class\n```python\n{signal_file.read_text()}\n```"
    )

    enums_file = CODEBASE_DIR / "deepalpharesearch" / "trading" / "enums.py"
    context_parts.append(
        f"## Trading Enums\n```python\n{enums_file.read_text()}\n```"
    )

    # Market data interface
    market_data_file = CODEBASE_DIR / "deepalpharesearch" / "data" / "market_data.py"
    context_parts.append(
        f"## MultiLevelMarketData Interface\n```python\n{market_data_file.read_text()}\n```"
    )

    # Example strategy implementations
    examples_dir = (
        CODEBASE_DIR / "deepalpharesearch" / "strategy" / "example_implementations"
    )
    # Currently including just one example strategy
    simple_trend = examples_dir / "simple_trend_strategy" / "implementation.py"
    context_parts.append(
        f"## Example Strategy: SimpleTrendStrategy\n```python\n{simple_trend.read_text()}\n```"
    )

    return "\n\n".join(context_parts)

