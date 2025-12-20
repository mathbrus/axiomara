"""Calculate trading scenario for downtrend with DCA selling strategy.

This script simulates:
- Initial $50k BTC purchase at the third price point
- Then selling 1% of total portfolio value every 2 time units (starting at index 2)
- All trades incur 0.1% fees
"""


def calculate_downtrend_trades():
    """Calculate trade-by-trade breakdown for downtrend scenario."""
    # Prices array
    prices = [
        99.9,
        99.8001,
        99.7002999,
        99.6005997001,
        99.5009994002999,
        99.4014991002999,
        99.3020990001999,
        99.2027991001999,
        99.1035993001999,
        99.0044996002999,
        98.9055000002999,
        98.8066005002999,
        98.7078011001999,
        98.6091018001999,
        98.5105026001999,
        98.4120035001999,
        98.3136045001999,
        98.2153056001999,
        98.1171068001999,
        98.0190082001999,
    ]

    # Initial state
    initial_capital = 100000.0
    usd_balance = initial_capital
    btc_quantity = 0.0
    total_fees_paid = 0.0

    # Trade 1: Initial $50k purchase at index 2
    trade_num = 1
    price_idx = 2
    price = prices[price_idx]
    usd_to_spend = 50000.0  # Amount to use for buying BTC
    fee = usd_to_spend * 0.001  # Fee added on top
    total_cost = usd_to_spend + fee  # Total USD deducted from balance
    btc_bought = usd_to_spend / price  # Full amount used to buy BTC
    usd_balance -= total_cost
    btc_quantity += btc_bought
    total_fees_paid += fee
    portfolio_value = usd_balance + btc_quantity * price

    print("=" * 100)
    print("TRADE-BY-TRADE BREAKDOWN")
    print("=" * 100)
    print()
    print(f"TRADE {trade_num} (Initial $50k purchase):")
    print(f"  Price Index: {price_idx}")
    print(f"  BTC Price: {price:.10f} USD/BTC")
    print(f"  USD to Spend (on BTC): {usd_to_spend:.10f} USD")
    print(f"  Fee (0.1% added on top): {fee:.10f} USD")
    print(f"  Total Cost: {total_cost:.10f} USD")
    print(f"  BTC Bought: {btc_bought:.10f} BTC")
    print(f"  USD Balance: {usd_balance:.10f} USD")
    print(f"  BTC Quantity: {btc_quantity:.10f} BTC")
    print(f"  Portfolio Value: {portfolio_value:.10f} USD")
    print(
        f"  ROI: {((portfolio_value - initial_capital) / initial_capital * 100):.10f}%"
    )
    print(f"  Total Fees Paid: {total_fees_paid:.10f} USD")
    print()

    # Selling trades: every 2 units of time starting at index 2, plus the last one
    # Indices: 2, 4, 6, 8, 10, 12, 14, 16, 18, 19
    sell_indices = [2, 4, 6, 8, 10, 12, 14, 16, 18, 19]

    for i, price_idx in enumerate(sell_indices, start=2):
        price = prices[price_idx]
        # Calculate current portfolio value before selling
        portfolio_value_before = usd_balance + btc_quantity * price
        # Sell 1% of total portfolio value
        target_usd_value = portfolio_value_before * 0.01
        # Convert USD value to BTC amount to sell
        btc_to_sell = target_usd_value / price
        gross_usd_received = btc_to_sell * price
        fee = gross_usd_received * 0.001  # Fee deducted from received amount
        net_usd_received = gross_usd_received - fee

        btc_quantity -= btc_to_sell
        usd_balance += net_usd_received
        total_fees_paid += fee
        portfolio_value = usd_balance + btc_quantity * price
        roi = (portfolio_value - initial_capital) / initial_capital * 100

        print(f"TRADE {i} (Sell 1% of total portfolio):")
        print(f"  Price Index: {price_idx}")
        print(f"  BTC Price: {price:.10f} USD/BTC")
        print(f"  Portfolio Value Before: {portfolio_value_before:.10f} USD")
        print(f"  Target USD Value (1% of portfolio): {target_usd_value:.10f} USD")
        print(f"  BTC to Sell: {btc_to_sell:.10f} BTC")
        print(f"  Gross USD Received: {gross_usd_received:.10f} USD")
        print(f"  Fee (0.1%): {fee:.10f} USD")
        print(f"  Net USD Received: {net_usd_received:.10f} USD")
        print(f"  BTC Quantity: {btc_quantity:.10f} BTC")
        print(f"  USD Balance: {usd_balance:.10f} USD")
        print(f"  Portfolio Value: {portfolio_value:.10f} USD")
        print(f"  ROI: {roi:.10f}%")
        print(f"  Total Fees Paid: {total_fees_paid:.10f} USD")
        print()

    # Final calculations
    final_price = prices[-1]
    final_portfolio_value = usd_balance + btc_quantity * final_price
    roi = ((final_portfolio_value - initial_capital) / initial_capital) * 100

    print("=" * 100)
    print("FINAL SUMMARY")
    print("=" * 100)
    print(f"Total Trades Completed: {len(sell_indices) + 1}")
    print(f"Final BTC Price: {final_price:.10f} USD/BTC")
    print(f"Final USD Balance: {usd_balance:.10f} USD")
    print(f"Final BTC Quantity: {btc_quantity:.10f} BTC")
    print(f"Final Portfolio Value: {final_portfolio_value:.10f} USD")
    print(f"Initial Capital: {initial_capital:.10f} USD")
    print(f"Total Fees Paid: {total_fees_paid:.10f} USD")
    print(f"ROI: {roi:.10f}%")
    print(f"Net Profit: {final_portfolio_value - initial_capital:.10f} USD")

    return {
        "total_trades": len(sell_indices) + 1,
        "final_portfolio_value": final_portfolio_value,
        "initial_capital": initial_capital,
        "total_fees_paid": total_fees_paid,
        "roi": roi,
        "net_profit": final_portfolio_value - initial_capital,
        "final_btc_quantity": btc_quantity,
        "final_usd_balance": usd_balance,
    }


if __name__ == "__main__":
    calculate_downtrend_trades()
