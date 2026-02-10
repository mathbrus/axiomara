from enum import Enum
import logging


class LogKey(Enum):
    """Enumeration of all log keys used for structured logging
    throughout the application.

    This enum defines all the standardized log keys that can be used to retrieve
    and categorize persisted logs. Each key corresponds to a specific event or
    operation in the system, enabling consistent logging and log retrieval.

    """

    EXPERIMENT_DATA_DOWNLOAD = "EXPERIMENT_DATA_DOWNLOAD"
    EXPERIMENT_BENCHMARK_DATA_DOWNLOAD = "EXPERIMENT_BENCHMARK_DATA_DOWNLOAD"
    EXPERIMENT_START = "EXPERIMENT_START"
    EXPERIMENT_SPAWN_TRIAL = "EXPERIMENT_SPAWN_TRIAL"
    EXPERIMENT_COMPLETE = "EXPERIMENT_COMPLETE"
    EXPERIMENT_ERROR = "EXPERIMENT_ERROR"
    EXPERIMENT_CONFIG_VALIDATION_ERROR_NUMBER_OF_TRIALS = (
        "EXPERIMENT_CONFIG_VALIDATION_ERROR_NUMBER_OF_TRIALS"
    )
    EXPERIMENT_CONFIG_VALIDATION_ERROR_BACKTESTING_CYCLE_WINDOW = (
        "EXPERIMENT_CONFIG_VALIDATION_ERROR_BACKTESTING_CYCLE_WINDOW"
    )
    EXPERIMENT_CONFIG_VALIDATION_ERROR_TRADING_EAC = (
        "EXPERIMENT_CONFIG_VALIDATION_ERROR_TRADING_EAC"
    )
    EXPERIMENT_DATA_MISSING = "EXPERIMENT_DATA_MISSING"
    TRIAL_START = "TRIAL_START"
    TRIAL_START_CYCLE = "TRIAL_START_CYCLE"
    TRIAL_END_DATA_REACHED = "TRIAL_END_DATA_REACHED"
    TRIAL_COMPLETE = "TRIAL_COMPLETE"
    TRIAL_ERROR = "TRIAL_ERROR"
    DATA_DOWNLOAD_START = "DATA_DOWNLOAD_START"
    DATA_DOWNLOAD_REUSE = "DATA_DOWNLOAD_REUSE"
    DATA_DOWNLOAD_CREATE_NEW = "DATA_DOWNLOAD_CREATE_NEW"
    DATA_DOWNLOAD_COMPLETE = "DATA_DOWNLOAD_COMPLETE"
    DATA_DOWNLOAD_FAILED_INCONSISTENT = "DATA_DOWNLOAD_FAILED_INCONSISTENT"
    DATA_DOWNLOAD_ERROR = "DATA_DOWNLOAD_ERROR"
    DATA_DOWNLOAD_OVERVIEW = "DATA_DOWNLOAD_OVERVIEW"
    DATA_DOWNLOAD_BATCH = "DATA_DOWNLOAD_BATCH"
    DATA_DOWNLOAD_BATCH_NO_DATA = "DATA_DOWNLOAD_BATCH_NO_DATA"
    DATA_DOWNLOAD_INCONSISTENCY_FIRST_TS = "DATA_DOWNLOAD_INCONSISTENCY_FIRST_TS"
    DATA_DOWNLOAD_INCONSISTENCY_LAST_TS = "DATA_DOWNLOAD_INCONSISTENCY_LAST_TS"
    MARKET_DATA_MASK_TIMESTAMP_TO_BEYOND_LAST_TIMESTAMP = (
        "MARKET_DATA_MASK_TIMESTAMP_TO_BEYOND_LAST_TIMESTAMP"
    )
    MARKET_DATA_HANDLER_LOAD_TABLE_NOT_FOUND = (
        "MARKET_DATA_HANDLER_LOAD_TABLE_NOT_FOUND"
    )
    STRATEGY_INSERTION_COMPLETE = "STRATEGY_INSERTION_COMPLETE"
    STRATEGY_INSERTION_LOADING_ERROR = "STRATEGY_INSERTION_LOADING_ERROR"
    STRATEGY_INSERTION_VALIDATION_ERROR = "STRATEGY_INSERTION_VALIDATION_ERROR"
    STRATEGY_INSERTION_METADATA_GENERATION_ERROR = (
        "STRATEGY_INSERTION_METADATA_GENERATION_ERROR"
    )
    STRATEGY_INSERTION_UPLOADING_ERROR = "STRATEGY_INSERTION_UPLOADING_ERROR"
    STRATEGY_INSERTION_METADATA_INSERTION_ERROR = (
        "STRATEGY_INSERTION_METADATA_INSERTION_ERROR"
    )
    STRATEGY_INSERTION_UNKNOWN_ERROR = "STRATEGY_INSERTION_UNKNOWN_ERROR"
    STRATEGY_CYCLE_EXECUTION_TIME = "STRATEGY_CYCLE_EXECUTION_TIME"
    STRATEGY_CUSTOM_DEBUG = "STRATEGY_CUSTOM_DEBUG"
    STRATEGY_CUSTOM_INFO = "STRATEGY_CUSTOM_INFO"
    STRATEGY_CUSTOM_WARNING = "STRATEGY_CUSTOM_WARNING"
    STRATEGY_CUSTOM_ERROR = "STRATEGY_CUSTOM_ERROR"
    TRADING_MANAGER_ORDER_CANCELED = "TRADING_MANAGER_ORDER_CANCELED"
    TRADING_MANAGER_ORDER_SUBMITTED = "TRADING_MANAGER_ORDER_SUBMITTED"
    TRADING_MANAGER_TRANSFER_SUBMITTED = "TRADING_MANAGER_TRANSFER_SUBMITTED"
    TRADING_MANAGER_ORDER_NOT_IN_EXECUTION_TERRITORY = (
        "TRADING_MANAGER_ORDER_NOT_IN_EXECUTION_TERRITORY"
    )
    TRADING_MANAGER_ORDER_FILLED = "TRADING_MANAGER_ORDER_FILLED"
    TRADING_MANAGER_ORDER_INSUFFICIENT_FUNDS = (
        "TRADING_MANAGER_ORDER_INSUFFICIENT_FUNDS"
    )
    TRADING_MANAGER_TRANSFER_COMPLETED = "TRADING_MANAGER_TRANSFER_COMPLETED"
    TRADING_MANAGER_TRANSFER_INSUFFICIENT_FUNDS = (
        "TRADING_MANAGER_TRANSFER_INSUFFICIENT_FUNDS"
    )
    RISK_MANAGER_PNL_GUARDRAIL_ORDER_GENERATED = (
        "RISK_MANAGER_PNL_GUARDRAIL_ORDER_GENERATED"
    )
    RISK_MANAGER_EXPOSURE_GUARDRAIL_ORDERS_GENERATED = (
        "RISK_MANAGER_EXPOSURE_GUARDRAIL_ORDERS_GENERATED"
    )
    STRATEGY_INITIAL_ALLOCATION_ORDER_GENERATED = (
        "STRATEGY_INITIAL_ALLOCATION_ORDER_GENERATED"
    )
    REBALANCER_NEW_TRANSFER = "REBALANCER_NEW_TRANSFER"
    TRIAL_PERFORMANCE_METRICS = "TRIAL_PERFORMANCE_METRICS"
    TRIAL_OPERATIONS_METRICS = "TRIAL_OPERATIONS_METRICS"
    AGENT_RUN_START = "AGENT_RUN_START"
    AGENT_RUN_COMPLETE = "AGENT_RUN_COMPLETE"


LOG_MESSAGES = {
    LogKey.EXPERIMENT_DATA_DOWNLOAD: {
        "level": logging.DEBUG,
        "message": "Downloading data required for the experiment {experiment_id}.",
    },
    LogKey.EXPERIMENT_BENCHMARK_DATA_DOWNLOAD: {
        "level": logging.DEBUG,
        "message": "Downloading benchmark data required for "
        "the experiment {experiment_id}.",
    },
    LogKey.EXPERIMENT_START: {
        "level": logging.DEBUG,
        "message": "Starting experiment {experiment_id}.",
    },
    LogKey.EXPERIMENT_SPAWN_TRIAL: {
        "level": logging.DEBUG,
        "message": "Spawning trial {trial_id} with parameters {params}.",
    },
    LogKey.EXPERIMENT_COMPLETE: {
        "level": logging.DEBUG,
        "message": "Experiment {experiment_id} completed.",
    },
    LogKey.EXPERIMENT_ERROR: {
        "level": logging.ERROR,
        "message": "Experiment {experiment_id} failed with error {error}.",
    },
    LogKey.EXPERIMENT_CONFIG_VALIDATION_ERROR_NUMBER_OF_TRIALS: {
        "level": logging.ERROR,
        "message": "Number of trials ({number_of_trials}) not equal to "
        "the number of parameter values ({number_of_parameter_values}) "
        "of parameter {parameter_name}.",
    },
    LogKey.EXPERIMENT_CONFIG_VALIDATION_ERROR_BACKTESTING_CYCLE_WINDOW: {
        "level": logging.ERROR,
        "message": "Backtesting cycle window ({backtesting_cycle_window}) "
        "is smaller than the candle interval ({candle_interval}).",
    },
    LogKey.EXPERIMENT_CONFIG_VALIDATION_ERROR_TRADING_EAC: {
        "level": logging.ERROR,
        "message": "Exchange {exchange} and asset {asset} used for the "
        "initial allocation assets are not part "
        "of the trading_eac.",
    },
    LogKey.EXPERIMENT_DATA_MISSING: {
        "level": logging.ERROR,
        "message": "Required market data objects {rmdis} are either "
        "missing or failed.",
    },
    LogKey.TRIAL_START: {
        "level": logging.DEBUG,
        "message": "Starting trial {trial_id}.",
    },
    LogKey.TRIAL_START_CYCLE: {
        "level": logging.DEBUG,
        "message": "Starting backtesting cycle {cycle} with "
        "timestamp {current_timestamp}.",
    },
    LogKey.TRIAL_END_DATA_REACHED: {
        "level": logging.DEBUG,
        "message": "Reached the end of the market data, stopping trial.",
    },
    LogKey.TRIAL_COMPLETE: {
        "level": logging.DEBUG,
        "message": "Trial {trial_id} completed.",
    },
    LogKey.TRIAL_ERROR: {
        "level": logging.ERROR,
        "message": "Trial {trial_id} failed with error {error}.",
    },
    LogKey.DATA_DOWNLOAD_START: {
        "level": logging.DEBUG,
        "message": "Downloading data for pair {pair} on exchange "
        "{exchange} since {since} until {until} with "
        "candle interval {candle_interval}.",
    },
    LogKey.DATA_DOWNLOAD_REUSE: {
        "level": logging.DEBUG,
        "message": "A compatible market data object already exists, reusing it.",
    },
    LogKey.DATA_DOWNLOAD_CREATE_NEW: {
        "level": logging.DEBUG,
        "message": "No compatible market data object found, creating a new one.",
    },
    LogKey.DATA_DOWNLOAD_COMPLETE: {
        "level": logging.DEBUG,
        "message": "Market data object {market_data_id} downloaded and persisted.",
    },
    LogKey.DATA_DOWNLOAD_FAILED_INCONSISTENT: {
        "level": logging.WARNING,
        "message": "Market data object {market_data_id} downloaded but "
        "is inconsistent.",
    },
    LogKey.DATA_DOWNLOAD_ERROR: {
        "level": logging.ERROR,
        "message": "Error downloading and persisting data: {error}.",
    },
    LogKey.DATA_DOWNLOAD_OVERVIEW: {
        "level": logging.DEBUG,
        "message": "Downloading {total_rows_needed} rows in {num_batches} "
        "batches of max {batch_size} rows each.",
    },
    LogKey.DATA_DOWNLOAD_BATCH: {
        "level": logging.DEBUG,
        "message": "Downloading batch {batch_num} of {num_batches}.",
    },
    LogKey.DATA_DOWNLOAD_BATCH_NO_DATA: {
        "level": logging.WARNING,
        "message": "No data returned for batch {batch_num} of "
        "{num_batches}, stopping pagination.",
    },
    LogKey.DATA_DOWNLOAD_INCONSISTENCY_FIRST_TS: {
        "level": logging.WARNING,
        "message": "The first timestamp ({first_ts}) is not close enough "
        "to the start_ts ({start_ts}), considering the candle_interval.",
    },
    LogKey.DATA_DOWNLOAD_INCONSISTENCY_LAST_TS: {
        "level": logging.WARNING,
        "message": "The last timestamp ({last_ts}) is not close enough to "
        "the end_ts ({end_ts}), considering the candle_interval.",
    },
    LogKey.MARKET_DATA_MASK_TIMESTAMP_TO_BEYOND_LAST_TIMESTAMP: {
        "level": logging.WARNING,
        "message": "The timestamp to mask ({timestamp_to}) is beyond the "
        "latest timestamp ({latest_timestamp}), stopping masking.",
    },
    LogKey.MARKET_DATA_HANDLER_LOAD_TABLE_NOT_FOUND: {
        "level": logging.WARNING,
        "message": "Table {table_id} does not exist: {error}.",
    },
    LogKey.STRATEGY_INSERTION_COMPLETE: {
        "level": logging.INFO,
        "message": "Strategy {strategy_name} inserted.",
    },
    LogKey.STRATEGY_INSERTION_LOADING_ERROR: {
        "level": logging.ERROR,
        "message": "Error while loading strategy {strategy_name}: {error}.",
    },
    LogKey.STRATEGY_INSERTION_VALIDATION_ERROR: {
        "level": logging.ERROR,
        "message": "Error while validating strategy {strategy_name}: {error}.",
    },
    LogKey.STRATEGY_INSERTION_METADATA_GENERATION_ERROR: {
        "level": logging.ERROR,
        "message": "Error while generating metadata for strategy "
        "{strategy_name}: {error}.",
    },
    LogKey.STRATEGY_INSERTION_UPLOADING_ERROR: {
        "level": logging.ERROR,
        "message": "Error while uploading strategy {strategy_name}: {error}.",
    },
    LogKey.STRATEGY_INSERTION_METADATA_INSERTION_ERROR: {
        "level": logging.ERROR,
        "message": "Error while inserting metadata for strategy "
        "{strategy_name}: {error}.",
    },
    LogKey.STRATEGY_INSERTION_UNKNOWN_ERROR: {
        "level": logging.ERROR,
        "message": "Unknown error while inserting strategy "
        "{strategy_name}: {error}.",
    },
    LogKey.STRATEGY_CYCLE_EXECUTION_TIME: {
        "level": logging.DEBUG,
        "message": "Cycle execution time: {execution_time} seconds.",
    },
    LogKey.STRATEGY_CUSTOM_DEBUG: {
        "level": logging.DEBUG,
        "message": "{message}",
    },
    LogKey.STRATEGY_CUSTOM_INFO: {
        "level": logging.INFO,
        "message": "{message}",
    },
    LogKey.STRATEGY_CUSTOM_WARNING: {
        "level": logging.WARNING,
        "message": "{message}",
    },
    LogKey.STRATEGY_CUSTOM_ERROR: {
        "level": logging.ERROR,
        "message": "{message}",
    },
    LogKey.TRADING_MANAGER_ORDER_CANCELED: {
        "level": logging.INFO,
        "message": "Order for {pair} on {exchange} canceled.",
    },
    LogKey.TRADING_MANAGER_ORDER_SUBMITTED: {
        "level": logging.INFO,
        "message": "Submitted {type} {side} order with qty of {qty} "
        "and price of {price} for {pair} on {exchange} "
        "at timestamp {timestamp}. ID : {id}",
    },
    LogKey.TRADING_MANAGER_TRANSFER_SUBMITTED: {
        "level": logging.INFO,
        "message": "Transfer of {qty} {asset} from {from_exchange} to "
        "{to_exchange} submitted at timestamp {timestamp}.",
    },
    LogKey.TRADING_MANAGER_ORDER_NOT_IN_EXECUTION_TERRITORY: {
        "level": logging.DEBUG,
        "message": "Order {id} is not in execution territory at "
        "timestamp {timestamp}, keeping "
        "it in the orderbook.",
    },
    LogKey.TRADING_MANAGER_ORDER_FILLED: {
        "level": logging.INFO,
        "message": "Order {id} filled at price {filled_price} "
        "with slippage {slippage} and fee {fee} at timestamp {timestamp}.",
    },
    LogKey.TRADING_MANAGER_ORDER_INSUFFICIENT_FUNDS: {
        "level": logging.WARNING,
        "message": "{order_side} order failed : Available balance of "
        "{available_balance} {asset} is smaller than required amount of "
        "{required_amount}.",
    },
    LogKey.TRADING_MANAGER_TRANSFER_COMPLETED: {
        "level": logging.DEBUG,
        "message": "Transfer {id} completed.",
    },
    LogKey.TRADING_MANAGER_TRANSFER_INSUFFICIENT_FUNDS: {
        "level": logging.WARNING,
        "message": "Transfer failed : Available balance of "
        "{available_balance} {asset} from {from_exchange} is smaller "
        "than required amount of {required_amount}.",
    },
    LogKey.RISK_MANAGER_PNL_GUARDRAIL_ORDER_GENERATED: {
        "level": logging.INFO,
        "message": "Generated pnl guardrail order for {pair} "
        "given {unrealized_pnl_percentage} % of unrealized pnl.",
    },
    LogKey.RISK_MANAGER_EXPOSURE_GUARDRAIL_ORDERS_GENERATED: {
        "level": logging.INFO,
        "message": "Generated {number_exposure_guardrails_orders} "
        "exposure guardrail orders "
        "to compensate for {asset} exposure of {exposure} %.",
    },
    LogKey.STRATEGY_INITIAL_ALLOCATION_ORDER_GENERATED: {
        "level": logging.INFO,
        "message": "Generated initial allocation order: allocating "
        "{allocation_percentage} % of {portfolio_balance} "
        "{portfolio_currency} to {asset} on {exchange} "
        "(qty: {qty}, price: {price}).",
    },
    LogKey.REBALANCER_NEW_TRANSFER: {
        "level": logging.INFO,
        "message": "New rebalancing transfer : {qty} {asset} "
        "from {from_exchange} to {to_exchange}.",
    },
    LogKey.TRIAL_PERFORMANCE_METRICS: {
        "level": logging.DEBUG,
        "message": "{timestamp};{portfolio_value};{roi};{net_profit}",
    },
    LogKey.TRIAL_OPERATIONS_METRICS: {
        "level": logging.DEBUG,
        "message": "{timestamp};{total_filled_orders};"
        "{total_completed_transfers};"
        "{total_fees_paid}",
    },
    LogKey.AGENT_RUN_START: {
        "level": logging.INFO,
        "message": "{session_id};{run_number};{started_at_iso};{llm_config_json}",
    },
    LogKey.AGENT_RUN_COMPLETE: {
        "level": logging.INFO,
        "message": "{session_id};{run_number};{started_at_iso};{completed_at_iso};"
        "{duration_seconds};{nodes_executed};{llm_calls};{input_tokens};"
        "{output_tokens};{total_tokens};{code_validation_attempts}",
    },
}
