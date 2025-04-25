import logging

CONFIG = {
    "logging": {
        "main_logging_level" : logging.INFO,
        "third_party_logging_level" : logging.WARNING
    },
    "data": {
        "data_dir": "./persisted_data",
    },
    "download_data": {
        "exchanges": ["binance", "bitfinex"],
        "since": "2025-03-12T00:00:00Z",
        "until": "2025-03-12T10:00:00Z",
        "candle_interval": "1m",
        "pairs": ["BTC/USDT", "ETH/USDT"],
    },
}