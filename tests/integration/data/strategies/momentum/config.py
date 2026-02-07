"""Experiment configuration for the MomentumStrategy."""


def get_experiment_config() -> dict:
    """Return a complete test experiment configuration for MomentumStrategy.

    This config is scenario-agnostic and works for all scenarios.

    Returns:
        Dictionary containing the full experiment configuration.
    """
    return {
        "number_of_trials": 1,
        "strategy_name": "MomentumStrategy",
        "strategy_version": "2.0.0",
        "strategy_parameters": {
            "fast_period": [3],
            "slow_period": [5],
            "signal_period": [3],
            "volume_ma_period": [3],
            "volume_threshold": [1.5],
            "momentum_threshold": [0.001],
            "candle_focus": ["close"],
            "individual_take_profit": [0.20],
            "individual_stop_loss": [-0.20],
            "max_single_exposure": [0.70],
            "max_open_orders": [5],
            "initial_allocation_assets": [["BTC"]],
            "initial_allocation_percentages": [[0.5]],
            "rebalance_exchanges": [["binance"]],
            "rebalance_assets": [["USDT"]],
            "rebalancing_strategy": ["uniform"],
            "rebalancing_strategy_margin": [0.01],
        },
        "trading_eac": [["binance", "BTC"]],
        "benchmark_eac": ["binance", "BTC"],
        "since": "2024-01-01T00:00:00Z",
        "until": "2024-01-01T00:20:00Z",
        "candle_interval": "1m",
        "portfolio_currency": "USDT",
        "initial_investment": {"binance": 100000.0},
        "backtesting_cycle_window": 120000,
        "max_backtesting_cycles": 50,
    }
