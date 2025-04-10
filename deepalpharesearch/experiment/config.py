EXPERIMENT_CONFIG = {
    "experiment_id": "my_experiment",
    "strategies_module": "deepalpharesearch.strategies_implementation.example_strategy",
    "strategy_name": "ExampleStrategy",
    "number_of_trials": 5,
    "strategy_parameters": {
        "lookback_period" : [1, 2, 3, 4, 5],
    }
}