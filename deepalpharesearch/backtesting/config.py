BACKTESTING_CONFIG = {
    "strategy": {
        # TODO : replace this with module instead of file
        "strategies_module": "deepalpharesearch.strategies_implementation.example_strategy",
        "strategy_name": "ExampleStrategy"
    },
    "trading": {
        "exchanges": ["binance"],
        "pairs": ["BTC/USDT"]
    },
    "initial_investment": {
        "USDT": 1000
    },
    "timeframe": {
        "start": "2025-02-01T00:00:00Z", # iso8601 format
        "end": "2025-02-02T00:00:00Z" # iso8601 format
    },
    "granularity": {
        "act_every_x_candles" : 100
    },
}