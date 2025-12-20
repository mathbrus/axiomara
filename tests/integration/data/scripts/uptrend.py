"""Calculate trading scenario for uptrend with DCA strategy.

This script simulates:
- Initial $50k BTC purchase at the third price point
- Then buying 1% of portfolio value every 2 time units
- All trades incur 0.1% fees
"""


def calculate_uptrend_trades():
    """Calculate trade-by-trade breakdown for uptrend scenario."""
    # Prices array
    prices = [
        100.1,
        100.2001,
        100.3003001,
        100.4006004001,
        100.5010010005001,
        100.6014020010006,
        100.7018035020017,
        100.8022055030037,
        100.9026080040067,
        101.0030110050107,
        101.1034145060157,
        101.2038185070218,
        101.3042230080289,
        101.4046280090370,
        101.5050335100461,
        101.6054395110562,
        101.7058460120673,
        101.8062530130794,
        101.9066605140925,
        102.0070685151066,
    ]

    # Initial state
    usd_balance = 100000.0
    btc_quantity = 0.0
    total_fees_paid = 0.0

    # Trade indices: initial at index 2, then 1% trades at 2, 4, 6, 8, 10, 12, 14, 16, 18, 19
    trade_indices = [2, 2, 4, 6, 8, 10, 12, 14, 16, 18, 19]  # 11 trades total

    print("=" * 100)
    print("TRADE-BY-TRADE BREAKDOWN (11 TRADES TOTAL)")
    print("=" * 100)
    print()

    # Trade 1: Initial $50k purchase at index 2
    trade_num = 1
    price_idx = trade_indices[0]
    price = prices[price_idx]
    usd_to_spend = 50000.0  # Amount to use for buying BTC
    fee = usd_to_spend * 0.001  # Fee added on top
    total_cost = usd_to_spend + fee  # Total USD deducted from balance
    btc_bought = usd_to_spend / price  # Full amount used to buy BTC
    usd_balance -= total_cost
    btc_quantity += btc_bought
    total_fees_paid += fee
    portfolio_value = usd_balance + btc_quantity * price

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
    print(f"  Total Fees Paid: {total_fees_paid:.10f} USD")
    print()

    # Subsequent trades: 1% of portfolio value
    for i, price_idx in enumerate(trade_indices[1:], start=2):
        price = prices[price_idx]
        portfolio_value = usd_balance + btc_quantity * price
        usd_to_spend = portfolio_value * 0.01  # Amount to use for buying BTC
        fee = usd_to_spend * 0.001  # Fee added on top
        total_cost = usd_to_spend + fee  # Total USD deducted from balance
        btc_bought = usd_to_spend / price  # Full amount used to buy BTC
        usd_balance -= total_cost
        btc_quantity += btc_bought
        total_fees_paid += fee
        portfolio_value = usd_balance + btc_quantity * price

        print(f"TRADE {i} (1% of portfolio):")
        print(f"  Price Index: {price_idx}")
        print(f"  BTC Price: {price:.10f} USD/BTC")
        print(
            f"  Portfolio Value Before Trade: {portfolio_value + total_cost:.10f} USD"
        )
        print(f"  USD to Spend (1% of portfolio, on BTC): {usd_to_spend:.10f} USD")
        print(f"  Fee (0.1% added on top): {fee:.10f} USD")
        print(f"  Total Cost: {total_cost:.10f} USD")
        print(f"  BTC Bought: {btc_bought:.10f} BTC")
        print(f"  USD Balance: {usd_balance:.10f} USD")
        print(f"  BTC Quantity: {btc_quantity:.10f} BTC")
        print(f"  Portfolio Value After Trade: {portfolio_value:.10f} USD")
        print(f"  Total Fees Paid: {total_fees_paid:.10f} USD")
        print()

    # Final calculations
    final_price = prices[-1]
    final_portfolio_value = usd_balance + btc_quantity * final_price
    initial_capital = 100000.0
    roi = ((final_portfolio_value - initial_capital) / initial_capital) * 100

    print("=" * 100)
    print("FINAL SUMMARY")
    print("=" * 100)
    print(f"Total Trades Completed: {len(trade_indices)}")
    print(f"Final BTC Price: {final_price:.10f} USD/BTC")
    print(f"Final USD Balance: {usd_balance:.10f} USD")
    print(f"Final BTC Quantity: {btc_quantity:.10f} BTC")
    print(f"Final Portfolio Value: {final_portfolio_value:.10f} USD")
    print(f"Initial Capital: {initial_capital:.10f} USD")
    print(f"Total Fees Paid: {total_fees_paid:.10f} USD")
    print(f"ROI: {roi:.10f}%")
    print(f"Net Profit: {final_portfolio_value - initial_capital:.10f} USD")

    return {
        "total_trades": len(trade_indices),
        "final_portfolio_value": final_portfolio_value,
        "initial_capital": initial_capital,
        "total_fees_paid": total_fees_paid,
        "roi": roi,
        "net_profit": final_portfolio_value - initial_capital,
        "final_btc_quantity": btc_quantity,
        "final_usd_balance": usd_balance,
    }


if __name__ == "__main__":
    calculate_uptrend_trades()
