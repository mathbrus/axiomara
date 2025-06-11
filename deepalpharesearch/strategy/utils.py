import importlib

from deepalpharesearch.strategy.strategy import Strategy


def get_strategy(config: dict) -> Strategy:
    """
    Load and return a strategy class based on configuration.

    This function dynamically imports a strategy module and retrieves
    the specified strategy class from it. The strategy class must be
    a subclass of the base Strategy class.

    Args:
    ----
        config: Configuration dictionary containing:
            - module: The Python module path to import
            - name: The name of the strategy class to load

    Returns:
    -------
        The strategy class (not an instance)

    Raises:
    ------
        ImportError: If the specified module cannot be imported
        AttributeError: If the specified strategy class cannot be found
            in the module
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
            f"Strategy class '{config['name']}' not found "
            f"in module '{config['module']}': {str(e)}"
        )
