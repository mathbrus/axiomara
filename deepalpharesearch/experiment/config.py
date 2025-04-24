EXPERIMENT_CONFIG = {
    "experiment_id": "my_experiment15",
    "strategies_module": "deepalpharesearch.strategies_implementation.example_strategy",
    "strategy_name": "ExampleStrategy",
    "number_of_trials": 5,
    "strategy_parameters": {
        "lookback_periods" : [1, 10, 50, 150, 300],
    }
}