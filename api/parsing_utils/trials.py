from shared.logging.logs import LogKey


def parse_trial_performance_metrics(raw_logs: str) -> dict:
    """Parse the trial performance metrics from the raw logs.

    Args:
    ----
        raw_logs: The raw logs of the trial.

    Returns:
    -------
        A dictionary containing the trial performance metrics.

    """
    performance_logkey = LogKey.TRIAL_PERFORMANCE_METRICS.value

    performance_metrics = {
        "timestamp": [],
        "portfolio_value": [],
        "roi": [],
        "net_profit": [],
    }
    for line in raw_logs.split("\n"):
        if performance_logkey in line:
            # Extract the data part after the log key
            data_start = (
                line.find(f"[{performance_logkey}]")
                + len(f"[{performance_logkey}]")
                + 1
            )
            data_part = line[data_start:].strip()

            # Split the semicolon-separated values
            timestamp, portfolio_value, roi, net_profit = data_part.split(";")
            performance_metrics["timestamp"].append(int(timestamp))
            performance_metrics["portfolio_value"].append(float(portfolio_value))
            performance_metrics["roi"].append(float(roi))
            performance_metrics["net_profit"].append(float(net_profit))

    return performance_metrics


def parse_trial_operations_metrics(raw_logs: str) -> dict:
    """Parse the trial operations metrics from the raw logs.

    Args:
    ----
        raw_logs: The raw logs of the trial.

    Returns:
    -------
        A dictionary containing the trial operations metrics.

    """
    operations_logkey = LogKey.TRIAL_OPERATIONS_METRICS.value
    risk_management_pnl_guardrail_orders_logkey = (
        LogKey.RISK_MANAGER_PNL_GUARDRAIL_ORDER_GENERATED.value
    )
    risk_management_exposure_guardrail_orders_logkey = (
        LogKey.RISK_MANAGER_EXPOSURE_GUARDRAIL_ORDERS_GENERATED.value
    )
    rebalancing_transfers_logkey = LogKey.REBALANCER_NEW_TRANSFER.value

    total_risk_management_pnl_guardrail_orders = 0
    total_risk_management_exposure_guardrail_orders = 0
    total_rebalancing_transfers = 0

    operations_metrics = {
        "timestamp": [],
        "total_filled_orders": [],
        "total_completed_transfers": [],
        "total_fees_paid": [],
        "total_risk_management_pnl_guardrail_orders": [],
        "total_risk_management_exposure_guardrail_orders": [],
        "total_rebalancing_transfers": [],
    }
    for line in raw_logs.split("\n"):
        if risk_management_pnl_guardrail_orders_logkey in line:
            total_risk_management_pnl_guardrail_orders += 1
        if risk_management_exposure_guardrail_orders_logkey in line:
            total_risk_management_exposure_guardrail_orders += 1
        if rebalancing_transfers_logkey in line:
            total_rebalancing_transfers += 1
        if operations_logkey in line:
            # Extract the data part after the log key
            data_start = (
                line.find(f"[{operations_logkey}]") + len(f"[{operations_logkey}]") + 1
            )
            data_part = line[data_start:].strip()

            # Split the semicolon-separated values
            (
                timestamp,
                total_filled_orders,
                total_completed_transfers,
                total_fees_paid,
            ) = data_part.split(";")
            operations_metrics["timestamp"].append(int(timestamp))
            operations_metrics["total_filled_orders"].append(int(total_filled_orders))
            operations_metrics["total_completed_transfers"].append(
                int(total_completed_transfers)
            )
            operations_metrics["total_fees_paid"].append(float(total_fees_paid))
            operations_metrics["total_risk_management_pnl_guardrail_orders"].append(
                total_risk_management_pnl_guardrail_orders
            )
            operations_metrics[
                "total_risk_management_exposure_guardrail_orders"
            ].append(total_risk_management_exposure_guardrail_orders)
            operations_metrics["total_rebalancing_transfers"].append(
                total_rebalancing_transfers
            )

    return operations_metrics
