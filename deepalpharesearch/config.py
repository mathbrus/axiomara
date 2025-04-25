import logging

CONFIG = {
    "logging": {
        "main_logging_level" : logging.INFO,
        "third_party_logging_level" : logging.WARNING
    },
    "data": {
        "data_dir": "./persisted_data",
        "data_size_margin": 0.1
    },
}