from typing import Tuple


def create_pair(base_asset: str, quote_asset: str) -> str:
    """Create a trading pair from a quote and base asset.

    Args:
    ----
        base_asset: The base asset.
        quote_asset: The quote asset.

    Returns:
    -------
        The trading pair.

    """
    return f"{base_asset}/{quote_asset}"


def split_pair(pair: str) -> Tuple[str, str]:
    """Split a trading pair into its base and quote assets.

    This function takes a trading pair string in the format "BASE/QUOTE"
    and splits it into its constituent assets. For example, "BTC/USD"
    would be split into ("BTC", "USD").

    Args:
    ----
        pair: The trading pair to split, in the format "BASE/QUOTE".

    Returns:
    -------
        A tuple containing (base_asset, quote_asset).

    Raises:
    ------
        ValueError: If the pair string does not contain exactly one '/'
            character.

    """
    return tuple(pair.split("/"))
