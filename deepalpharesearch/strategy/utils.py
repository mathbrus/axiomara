import importlib

from strategy.strategy import Strategy


def get_strategy(config: dict) -> Strategy:
    """Configuration currently needs to be the backtesting configuration, but needs to be expanded later on.

    Args:
    ----
        config (dict): Configuration dictionary containing 'module' and 'name' keys

    Returns:
    -------
        Strategy: The strategy class

    Raises:
    ------
        ImportError: If the module cannot be imported
        AttributeError: If the strategy class cannot be found in the module

    """
    try:
        module_ = importlib.import_module(config["module"])
        class_ = getattr(module_, config["name"])
        return class_
    except ImportError as e:
        raise ImportError(
            f"Failed to import strategy module '{config['module']}': {str(e)}"
        )
    except AttributeError as e:
        raise AttributeError(
            f"Strategy class '{config['name']}' not found in module '{config['module']}': {str(e)}"
        )
