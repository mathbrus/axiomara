import logging
from typing import List

from deepalpharesearch.trading.enums import RebalancingStrategy
from deepalpharesearch.trading.portfolio import Portfolio
from deepalpharesearch.trading.transfer import Transfer
from shared.logging.event_logger import EventLogger
from shared.logging.logs import LogKey


class Rebalancer:
    """Manages portfolio rebalancing operations across exchanges and assets.

    This class handles the rebalancing of the portfolio by managing transfers
    between exchanges and assets according to the configured rebalancing strategy.
    It ensures that the portfolio maintains the desired asset allocation and
    exchange distribution.

    Attributes
    ----------
        logger: The event logger for recording rebalancing operations.
        rebalance_exchanges: List of exchanges to rebalance on.
        rebalance_assets: List of assets to rebalance.
        rebalancing_strategy: The strategy to use for rebalancing operations.
        rebalancing_strategy_margin: The margin in percentage of the target balance
            above which the rebalancing strategy starts acting.

    """

    def __init__(self) -> None:
        """Initialize the rebalancer."""
        logger = logging.getLogger(__name__)
        self.logger = EventLogger(logger)
        self.rebalance_exchanges = []
        self.rebalance_assets = []
        self.rebalancing_strategy = None
        self.rebalancing_strategy_margin = 0.0

        self._current_cycle_timestamp = None

    def set_rebalance_exchanges(self, rebalance_exchanges: List[str]) -> None:
        """Set the list of exchanges to rebalance on.

        Args:
        ----
            rebalance_exchanges: List of exchange names to include in rebalancing.

        """
        self.rebalance_exchanges = rebalance_exchanges

    def set_rebalance_assets(self, rebalance_assets: List[str]) -> None:
        """Set the list of assets to rebalance.

        Args:
        ----
            rebalance_assets: List of asset symbols to include in rebalancing.

        """
        self.rebalance_assets = rebalance_assets

    def set_rebalancing_strategy(
        self, rebalancing_strategy: RebalancingStrategy
    ) -> None:
        """Set the rebalancing strategy to use.

        Args:
        ----
            rebalancing_strategy: The rebalancing strategy enum value to use.

        """
        self.rebalancing_strategy = rebalancing_strategy

    def set_rebalancing_strategy_margin(
        self, rebalancing_strategy_margin: float
    ) -> None:
        """Set the margin threshold for rebalancing strategy activation.

        Args:
        ----
            rebalancing_strategy_margin: The margin percentage above which
                the rebalancing strategy starts acting.

        """
        self.rebalancing_strategy_margin = rebalancing_strategy_margin

    def update_rebalancing(
        self,
        portfolio: Portfolio,
    ) -> List[Transfer]:
        """Main method of the rebalancer.

        This method updates the rebalancing of the portfolio based on the
        rebalancing strategy.

        Args:
        ----
            portfolio: The portfolio to update the rebalancing of.

        Returns:
        -------
            A list of transfers to rebalance the portfolio.

        """
        if self.rebalancing_strategy == RebalancingStrategy.NONE:
            rebalancing_transfers = []
            return rebalancing_transfers
        elif self.rebalancing_strategy == RebalancingStrategy.UNIFORM:
            rebalancing_transfers = self._update_rebalancing_uniform(
                portfolio=portfolio
            )
            return rebalancing_transfers

    def _update_rebalancing_uniform(
        self,
        portfolio: Portfolio,
    ) -> List[Transfer]:
        rebalancing_transfers = []
        portfolio_balances = portfolio.get_all_balances()
        for rebalance_asset in self.rebalance_assets:
            total_balance = portfolio_balances[rebalance_asset]
            target_balance = total_balance / len(self.rebalance_exchanges)
            positive_deltas = {}
            negative_deltas = {}
            for rebalance_exchange in self.rebalance_exchanges:
                exchange_balance = portfolio.get_balance(
                    asset=rebalance_asset, exchange=rebalance_exchange
                )
                delta = exchange_balance - target_balance
                if delta > 0.0:
                    positive_deltas[rebalance_exchange] = delta / target_balance
                else:
                    negative_deltas[rebalance_exchange] = delta / target_balance

            # Special case when portfolio is evenly distributed
            if len(positive_deltas) == 0 or len(negative_deltas) == 0:
                return []

            # Calculate the largest absolute delta across all exchanges
            largest_absolute_delta = max(
                max(positive_deltas.values()),
                max(abs(delta) for delta in negative_deltas.values()),
            )

            while largest_absolute_delta >= self.rebalancing_strategy_margin:
                # Find exchanges with largest positive and negative deltas
                max_positive_exchange = None
                max_negative_exchange = None

                max_positive_exchange = max(
                    positive_deltas.keys(), key=lambda x: positive_deltas[x]
                )
                max_negative_exchange = max(
                    negative_deltas.keys(), key=lambda x: abs(negative_deltas[x])
                )

                # Calculate transfer amount (minimum of absolute deltas percentage)
                transfer_amount_prc = min(
                    positive_deltas[max_positive_exchange],
                    abs(negative_deltas[max_negative_exchange]),
                )

                # Create transfer
                transfer = Transfer(
                    asset=rebalance_asset,
                    from_exchange=max_positive_exchange,
                    to_exchange=max_negative_exchange,
                    qty=transfer_amount_prc * target_balance,
                )
                rebalancing_transfers.append(transfer)
                self.logger.log(
                    LogKey.REBALANCER_NEW_TRANSFER,
                    qty=transfer_amount_prc * target_balance,
                    asset=rebalance_asset,
                    from_exchange=max_positive_exchange,
                    to_exchange=max_negative_exchange,
                )

                # Update deltas
                positive_deltas[max_positive_exchange] -= transfer_amount_prc
                negative_deltas[max_negative_exchange] += transfer_amount_prc

                # Recalculate the largest absolute delta
                largest_absolute_delta = max(
                    max(positive_deltas.values()),
                    max(abs(delta) for delta in negative_deltas.values()),
                )
        return rebalancing_transfers
