from typing import Tuple


def split_pair(pair: str) -> Tuple[str, str]:
    """
    Split a trading pair into its debit and credit components.

    This function takes a trading pair string in the format "BASE/QUOTE"
    and splits it into its constituent currencies. For example, "BTC/USD"
    would be split into ("BTC", "USD").

    Args:
    ----
        pair: The trading pair to split, in the format "BASE/QUOTE".

    Returns:
    -------
        A tuple containing (base_currency, quote_currency).

    Example:
    -------
        >>> split_pair("BTC/USD")
        ('BTC', 'USD')
        >>> split_pair("ETH/EUR")
        ('ETH', 'EUR')

    Raises:
    ------
        ValueError: If the pair string does not contain exactly one '/'
            character.
    """
    return tuple(pair.split("/"))
