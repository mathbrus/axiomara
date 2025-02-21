import importlib

from deepalpharesearch.strategy.strategy import Strategy

def get_strategy(config: dict) -> Strategy:
    """
    Configuration currently needs to be the backtesting configuration, but needs to be expanded later on.
    """
    module_ = importlib.import_module(config["strategy"]["strategies_module"])
    class_ = getattr(module_, config["strategy"]["strategy_name"])

    return class_