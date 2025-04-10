"""
Definition of cli arguments used in arguments.py
"""

# def check_int_positive(value: str) -> int:
#     try:
#         uint = int(value)
#         if uint <= 0:
#             raise ValueError
#     except ValueError:
#         raise ArgumentTypeError(
#             f"{value} is invalid for this parameter, should be a positive integer value"
#         )
#     return uint


# def check_int_nonzero(value: str) -> int:
#     try:
#         uint = int(value)
#         if uint == 0:
#             raise ValueError
#     except ValueError:
#         raise ArgumentTypeError(
#             f"{value} is invalid for this parameter, should be a non-zero integer value"
#         )
#     return uint

ARGS_COMMON = [
    "verbosity",
    "config",
]
ARGS_TRADE = [
    "some_argument"
]
ARGS_BACKTEST = [
    "timeframe"
]
ARGS_DOWNLOAD_DATA = [
    "since",
    "candle_interval"
]
ARGS_EXPERIMENT = [
    "some_argument",
]


class Arg:
    def __init__(self, *args, **kwargs):
        self.cli = args
        self.kwargs = kwargs


# List of available command line options
ARGUMENTS = {
    "verbosity": Arg(
        "-v",
        "--verbose",
        help="Verbose mode (-vv for more, -vvv to get all messages).",
        action="count",
    ),
    "config": Arg(
        "-c",
        "--config",
        help=f"Specify configuration file (default: `XXX` "
        f"or `config.json` whichever exists). "
        f"Multiple --config options may be used. "
        f"Can be set to `-` to read config from stdin.",
        action="append",
        metavar="PATH",
    ),
    # "logfile": Arg(
    #     "--logfile",
    #     "--log-file",
    #     help="Log to the file specified. Special values are: 'syslog', 'journald'. "
    #     "See the documentation for more details.",
    #     metavar="FILE",
    # ),
    # "strategy": Arg(
    #     "-s",
    #     "--strategy",
    #     help="Specify strategy class name which will be used by the bot.",
    #     metavar="NAME",
    # ),
    # "strategy_path": Arg(
    #     "--strategy-path",
    #     help="Specify additional strategy lookup path.",
    #     metavar="PATH",
    # ),
    # "dry_run": Arg(
    #     "--dry-run",
    #     help="Enforce dry-run for trading (removes Exchange secrets and simulates trades).",
    #     action="store_true",
    # ),
    # "dry_run_wallet": Arg(
    #     "--dry-run-wallet",
    #     "--starting-balance",
    #     help="Starting balance, used for backtesting / hyperopt and dry-runs.",
    #     type=float,
    # ),
    # # Trading
    "some_argument": Arg(
        "--some_argument",
        help="Just an example.",
    ),

    # # Backtesting
    "timeframe": Arg(
        "--timeframe",
        help="Specify timeframe for backtesting (`1m`, `5m`, `30m`, `1h`, `1d`).",
    ),
    # # Download data
    # "pairs_file": Arg(
    #     "--pairs-file",
    #     help="File containing a list of pairs. "
    #     "Takes precedence over --pairs or pairs configured in the configuration.",
    #     metavar="FILE",
    # ),
    "since": Arg(
        "--since",
        help="Specify since when to download data (format to be clarified...) .",
    ),
    "candle_interval": Arg(
        "--candle-interval",
        help="Candle size timeframe (`1m`, `5m`, `30m`, `1h`, `1d`)",
    ),
    # "download_trades": Arg(
    #     "--dl-trades",
    #     help="Download trades instead of OHLCV data.",
    #     action="store_true",
    # ),
    # "trades": Arg(
    #     "--trades",
    #     help="Work on trades data instead of OHLCV data.",
    #     action="store_true",
    # ),
    # "convert_trades": Arg(
    #     "--convert",
    #     help="Convert downloaded trades to OHLCV data. Only applicable in combination with "
    #     "`--dl-trades`. "
    #     "Will be automatic for exchanges which don't have historic OHLCV (e.g. Kraken). "
    #     "If not provided, use `trades-to-ohlcv` to convert trades data to OHLCV data.",
    #     action="store_true",
    # ),
}
