from pathlib import Path


CODEBASE_DIR = Path("/app/codebase")


def _escape_code_for_template(code: str) -> str:
    """Escape curly braces in code content for safe use in .format() templates.

    Args:
    ----
        code: Code string that may contain f-strings or other curly braces

    Returns:
    -------
        Code string with curly braces escaped (doubled)
    """
    return code.replace("{", "{{").replace("}", "}}")


def load_codebase_context() -> str:
    """Load relevant codebase files to include in LLM context.

    Returns
    -------
        Formatted string containing codebase context with code blocks

    """
    context_parts = []

    # Base strategy and parameters
    strategy_file = CODEBASE_DIR / "deepalpharesearch" / "strategy" / "strategy.py"
    strategy_content = _escape_code_for_template(strategy_file.read_text())
    context_parts.append(
        f"## BaseStrategy and BaseStrategyParameters\n```python\n{strategy_content}\n```"
    )

    # Trading modules
    order_file = CODEBASE_DIR / "deepalpharesearch" / "trading" / "order.py"
    order_content = _escape_code_for_template(order_file.read_text())
    context_parts.append(
        f"## Order Classes\n```python\n{order_content}\n```"
    )

    signal_file = CODEBASE_DIR / "deepalpharesearch" / "trading" / "signal.py"
    signal_content = _escape_code_for_template(signal_file.read_text())
    context_parts.append(
        f"## Signal Class\n```python\n{signal_content}\n```"
    )

    enums_file = CODEBASE_DIR / "deepalpharesearch" / "trading" / "enums.py"
    enums_content = _escape_code_for_template(enums_file.read_text())
    context_parts.append(
        f"## Trading Enums\n```python\n{enums_content}\n```"
    )

    # Market data interface
    market_data_file = CODEBASE_DIR / "deepalpharesearch" / "data" / "market_data.py"
    market_data_content = _escape_code_for_template(market_data_file.read_text())
    context_parts.append(
        f"## MultiLevelMarketData Interface\n```python\n{market_data_content}\n```"
    )

    # Example strategy implementations
    examples_dir = (
        CODEBASE_DIR / "deepalpharesearch" / "strategy" / "example_implementations"
    )
    # Currently including just one example strategy
    simple_trend = examples_dir / "simple_trend_strategy" / "implementation.py"
    simple_trend_content = _escape_code_for_template(simple_trend.read_text())
    context_parts.append(
        f"## Example Strategy: SimpleTrendStrategy\n```python\n{simple_trend_content}\n```"
    )

    return "\n\n".join(context_parts)

