from typing import Tuple


def split_pair(pair: str) -> Tuple[str, str]:
    """Splits a trading pair into its debit and credit components.

    Args:
    ----
        pair (str): The trading pair (e.g., "BTC/USD").

    Returns:
    -------
        tuple: A tuple containing the debit and credit currencies.

    """
    return tuple(pair.split("/"))
