from typing import ClassVar, Type

from deepalpharesearch.strategy.strategy import BaseStrategy, BaseStrategyParameters
from deepalpharesearch.trading.enums import OrderSide
from deepalpharesearch.trading.signal import Signal
from shared.logging.logs import LogKey


class ErrorStrategyParameters(BaseStrategyParameters):
    """Parameters for the error demonstration strategy.

    This strategy intentionally contains a Python error to demonstrate error handling.
    No additional parameters are needed.

    """

    pass


class ErrorStrategy(BaseStrategy):
    """Error demonstration trading strategy implementation.

    This strategy is intentionally designed with a Python error to demonstrate
    what happens when a strategy has an implementation error. The error will
    occur during runtime when the strategy attempts to execute.

    WARNING: This strategy will fail during execution due to an intentional bug.
    It is meant for testing error handling and should not be used in production.

    Attributes
    ----------
        parameters_model: The parameter model class for this strategy.
        version: The version of the strategy.
        description: A description of what the strategy does.

    """

    # Specify the parameters model for this strategy
    parameters_model: ClassVar[Type[ErrorStrategyParameters]] = ErrorStrategyParameters
    version: str = "1.0.0"
    description: str = (
        "Error demonstration strategy with intentional Python error "
        "to illustrate error handling."
    )

    def generate_signals(self) -> None:
        """Generate trading signals.

        This method contains an intentional error: it references a variable
        'undefined_variable' that is never defined, causing a NameError at runtime.

        """
        self.logger.log(
            LogKey.STRATEGY_CUSTOM_DEBUG,
            message="Generating signals for error strategy",
        )

        # INTENTIONAL ERROR: 'undefined_variable' is referenced but never defined
        # This will raise a NameError: name 'undefined_variable' is not defined
        if undefined_variable > 0:  # noqa
            # This code will never execute due to the error above
            for exchange, pair in self.data.get_exchange_pair_combinations():
                _, current_price = self.data.get_value_from_candle(
                    exchange,
                    pair,
                    "close",
                    index=-1,
                )

                signal = Signal(
                    pair=pair,
                    side=OrderSide.BUY,
                    price=current_price,
                    qty=1.0,
                    exchange=exchange,
                    order_creation_ts=self.data.last_timestamp,
                )
                self.signals.append(signal)
