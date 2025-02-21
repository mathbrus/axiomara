BACKTESTING_CONFIG = {
    "strategy": {
        # TODO : replace this with module instead of file
        "strategies_module": "deepalpharesearch.strategies_implementation.example_strategy",
        "strategy_name": "ExampleStrategy"
    },
    "exchange": "binance",
    "initial_investment": {
        "USDT": 1000
    },
    "timeframe": {
        "start": "2021-01-01T00:00:00Z", # iso8601 format
        "end": "2021-01-31T23:59:59Z" # iso8601 format
    }
}