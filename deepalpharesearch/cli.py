"""
This module contains the argument manager class
"""

from argparse import ArgumentParser, Namespace, _ArgumentGroup
from typing import Any

from deepalpharesearch.cli_arguments import ARGUMENTS, ARGS_COMMON, ARGS_TRADE, ARGS_BACKTEST, ARGS_DOWNLOAD_DATA, ARGS_EXPERIMENT
from deepalpharesearch.commands_entrypoint import start_backtesting, start_data_downloading, start_trading, start_experiment

class Arguments:
    """
    Arguments Class. Manage the arguments received by the cli
    """

    def __init__(self, args: list[str] | None) -> None:
        self.args = args
        self._parsed_arg: Namespace | None = None

    def get_parsed_arg(self) -> dict[str, Any]:
        """
        Return the list of arguments
        :return: List[str] List of arguments
        """
        if self._parsed_arg is None:
            self._build_subcommands()
            self._parsed_arg = self._parse_args()

        return vars(self._parsed_arg)

    def _parse_args(self) -> Namespace:
        """
        Parses given arguments and returns an argparse Namespace instance.
        """
        parsed_arg = self.parser.parse_args(self.args)

        return parsed_arg

    def _build_args(self, optionlist: list[str], parser: ArgumentParser | _ArgumentGroup) -> None:
        for val in optionlist:
            opt = ARGUMENTS[val]
            parser.add_argument(*opt.cli, dest=val, **opt.kwargs)

    def _build_subcommands(self) -> None:
        """
        Builds and attaches all subcommands.
        :return: None
        """
        # Build shared arguments (as group Common Options)
        _common_parser = ArgumentParser(add_help=False)
        self._build_args(optionlist=ARGS_COMMON, parser=_common_parser)

        # Build main command
        self.parser = ArgumentParser(
            prog="deepalpharesearch", description="AI Crypto Trading Bot"
        )

        subparsers = self.parser.add_subparsers(dest="command")

        # Add trade subcommand
        trade_cmd = subparsers.add_parser("trade", help="Trade module.")
        trade_cmd.set_defaults(func=start_trading) # Assign function to argument
        self._build_args(optionlist=ARGS_TRADE, parser=trade_cmd)

        # Add download-data subcommand
        download_data_cmd = subparsers.add_parser("download-data", help="Data downloading module.")
        download_data_cmd.set_defaults(func=start_data_downloading) # Assign function to argument
        self._build_args(optionlist=ARGS_DOWNLOAD_DATA, parser=download_data_cmd)

        # Add backtesting subcommand
        backtesting_cmd = subparsers.add_parser("backtesting", help="Backtesting module.")
        backtesting_cmd.set_defaults(func=start_backtesting) # Assign function to argument
        self._build_args(optionlist=ARGS_BACKTEST, parser=backtesting_cmd)

        # Add experiment subcommand
        experiment_cmd = subparsers.add_parser("experiment", help="Experiment module.")
        experiment_cmd.set_defaults(func=start_experiment) # Assign function to argument
        self._build_args(optionlist=ARGS_EXPERIMENT, parser=experiment_cmd)
