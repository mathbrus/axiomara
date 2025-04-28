BACKTESTING_CONFIG = {
    "general": {
        "max_number_of_backtesting_cycles": 20
    },
    "strategy": {
        # TODO : replace this with module instead of file
        "strategies_module": "deepalpharesearch.strategies_implementation.example_strategy",
        "strategy_name": "ExampleStrategy"
    },
    "strategy_parameters": {
        "lookback_periods": 1
    },
    "base_currency": "USDT",
    "trading": {
        "exchanges": ["binance", "bitfinex"],
        "pairs": ["BTC/USDT", "ETH/USDT"],
    },
    # Only USDT initial investments are currently supported
    "initial_investment": {
        "binance": {
            'USDT': 10_000_000.,
            'BTC': 10.,
            'ETH': 100.
            },
        "bitfinex": {
            'USDT': 10_000_000.,
            'BTC': 10.,
            'ETH': 10.
            }
    },
    "timeframe": {
        "start": "2025-03-12T00:00:00Z", # iso8601 format
        "end": "2025-03-12T10:00:00Z", # iso8601 format
        "candle_interval": "1m",
    },
    "granularity": {
        "refresh_rate" : 2_400_000, # in ms
    },
}