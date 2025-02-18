import logging

CONFIG = {
    "logging": {
        "main_logging_level" : logging.DEBUG,
        "third_party_logging_level" : logging.WARNING
    },
    "data": {
        "data_dir": "./persisted_data",
    },
    "download_data": {
        "exchanges": ["binance", "kraken"],
        "since": "2025-02-01T00:00:00Z",
        "candle_interval": "1m",
        "pairs": ["BTC/USDT", "ETH/USDT"],
    },
}