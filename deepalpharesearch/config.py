# THIS IS A LEGACY FILE THAT WILL BE REPLACED BY THE YAML CONFIG AT THE ROOT OF THE PROJECT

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