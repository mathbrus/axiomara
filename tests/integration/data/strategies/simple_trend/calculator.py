"""Calculate expected results for the simple trend strategy.

This script simulates:
- Initial $50k BTC purchase at the third price point (index 2)
- Buying or selling 1% of portfolio value every 2 time units
- Decision based on price change 2 periods back (if up: buy, if down: sell, if same: nothing)
- All trades incur 0.1% fees
"""


def calculate_trades():
    """Calculate trade-by-trade breakdown for the given scenario."""
    # Prices array from mock_market_data.py (noisy_trend close prices, 21 candles)
    prices = [
        102.5,
        98.2,
        101.8,
        97.5,
        103.2,
        96.8,
        104.5,
        95.2,
        105.8,
        94.5,
        107.2,
        93.8,
        108.5,
        92.2,
        109.8,
        91.5,
        111.2,
        90.8,
        112.5,
        90.0,
        113.8,
    ]

    # Initial state
    initial_capital = 100000.0
    usd_balance = initial_capital
    btc_quantity = 0.0
    total_fees_paid = 0.0
    trades_completed = 0

    print("=" * 100)
    print("TRADE-BY-TRADE BREAKDOWN")
    print("=" * 100)
    print()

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
    trades_completed += 1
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

    # Subsequent trades: every 2 units of time starting at index 2, then 4, 6, ..., 20
    # Trade indices: 2 (already done), then 4, 6, 8, 10, 12, 14, 16, 18, 20
    trade_indices = [2, 4, 6, 8, 10, 12, 14, 16, 18, 20]

    for price_idx in trade_indices:
        price = prices[price_idx]
        price_2_periods_back = prices[price_idx - 2]

        # Determine action: compare current price with price 2 periods back
        if price > price_2_periods_back:
            action = "BUY"
        elif price < price_2_periods_back:
            action = "SELL"
        else:
            action = "HOLD"  # Price unchanged, do nothing

        portfolio_value_before = usd_balance + btc_quantity * price

        if action == "BUY":
            # Buy 1% of portfolio value in BTC
            target_usd_value = portfolio_value_before * 0.01
            usd_to_spend = target_usd_value
            fee = usd_to_spend * 0.001  # Fee added on top
            total_cost = usd_to_spend + fee
            btc_bought = usd_to_spend / price
            usd_balance -= total_cost
            btc_quantity += btc_bought
            total_fees_paid += fee
            trades_completed += 1
            portfolio_value_after = usd_balance + btc_quantity * price

            trade_num += 1
            print(f"TRADE {trade_num} ({action} - 1% of portfolio):")
            print(f"  Price Index: {price_idx}")
            print(
                f"  Price 2 Periods Back (Index {price_idx - 2}): {price_2_periods_back:.10f} USD/BTC"
            )
            print(f"  Current BTC Price: {price:.10f} USD/BTC")
            print(f"  Price Change: {price - price_2_periods_back:.10f} USD/BTC (UP)")
            print(f"  Portfolio Value Before Trade: {portfolio_value_before:.10f} USD")
            print(f"  USD to Spend (1% of portfolio, on BTC): {usd_to_spend:.10f} USD")
            print(f"  Fee (0.1% added on top): {fee:.10f} USD")
            print(f"  Total Cost: {total_cost:.10f} USD")
            print(f"  BTC Bought: {btc_bought:.10f} BTC")
            print(f"  USD Balance: {usd_balance:.10f} USD")
            print(f"  BTC Quantity: {btc_quantity:.10f} BTC")
            print(f"  Portfolio Value After Trade: {portfolio_value_after:.10f} USD")
            print(f"  Total Fees Paid: {total_fees_paid:.10f} USD")
            print()

        elif action == "SELL":
            # Sell 1% of portfolio value in BTC
            target_usd_value = portfolio_value_before * 0.01
            btc_to_sell = target_usd_value / price
            gross_usd_received = btc_to_sell * price
            fee = gross_usd_received * 0.001  # Fee deducted from received amount
            net_usd_received = gross_usd_received - fee

            btc_quantity -= btc_to_sell
            usd_balance += net_usd_received
            total_fees_paid += fee
            trades_completed += 1
            portfolio_value_after = usd_balance + btc_quantity * price

            trade_num += 1
            print(f"TRADE {trade_num} ({action} - 1% of portfolio):")
            print(f"  Price Index: {price_idx}")
            print(
                f"  Price 2 Periods Back (Index {price_idx - 2}): {price_2_periods_back:.10f} USD/BTC"
            )
            print(f"  Current BTC Price: {price:.10f} USD/BTC")
            print(f"  Price Change: {price - price_2_periods_back:.10f} USD/BTC (DOWN)")
            print(f"  Portfolio Value Before Trade: {portfolio_value_before:.10f} USD")
            print(f"  Target USD Value (1% of portfolio): {target_usd_value:.10f} USD")
            print(f"  BTC to Sell: {btc_to_sell:.10f} BTC")
            print(f"  Gross USD Received: {gross_usd_received:.10f} USD")
            print(f"  Fee (0.1%): {fee:.10f} USD")
            print(f"  Net USD Received: {net_usd_received:.10f} USD")
            print(f"  USD Balance: {usd_balance:.10f} USD")
            print(f"  BTC Quantity: {btc_quantity:.10f} BTC")
            print(f"  Portfolio Value After Trade: {portfolio_value_after:.10f} USD")
            print(f"  Total Fees Paid: {total_fees_paid:.10f} USD")
            print()

        else:  # HOLD - do nothing
            print(f"NO TRADE at Index {price_idx} (HOLD - price unchanged):")
            print(f"  Price Index: {price_idx}")
            print(
                f"  Price 2 Periods Back (Index {price_idx - 2}): {price_2_periods_back:.10f} USD/BTC"
            )
            print(f"  Current BTC Price: {price:.10f} USD/BTC")
            print(
                f"  Price Change: {price - price_2_periods_back:.10f} USD/BTC (UNCHANGED)"
            )
            print(f"  Portfolio Value: {portfolio_value_before:.10f} USD")
            print(f"  USD Balance: {usd_balance:.10f} USD")
            print(f"  BTC Quantity: {btc_quantity:.10f} BTC")
            print(f"  Total Fees Paid: {total_fees_paid:.10f} USD")
            print()

    # Final calculations
    final_price = prices[-1]
    final_portfolio_value = usd_balance + btc_quantity * final_price
    roi = ((final_portfolio_value - initial_capital) / initial_capital) * 100

    print("=" * 100)
    print("FINAL SUMMARY")
    print("=" * 100)
    print(f"Total Trades Completed: {trades_completed}")
    print(f"Final BTC Price: {final_price:.10f} USD/BTC")
    print(f"Final USD Balance: {usd_balance:.10f} USD")
    print(f"Final BTC Quantity: {btc_quantity:.10f} BTC")
    print(f"Final Portfolio Value: {final_portfolio_value:.10f} USD")
    print(f"Initial Capital: {initial_capital:.10f} USD")
    print(f"Total Fees Paid: {total_fees_paid:.10f} USD")
    print(f"ROI: {roi:.10f}%")
    print(f"Net Profit: {final_portfolio_value - initial_capital:.10f} USD")

    return {
        "total_trades": trades_completed,
        "final_portfolio_value": final_portfolio_value,
        "initial_capital": initial_capital,
        "total_fees_paid": total_fees_paid,
        "roi": roi,
        "net_profit": final_portfolio_value - initial_capital,
        "final_btc_quantity": btc_quantity,
        "final_usd_balance": usd_balance,
    }


if __name__ == "__main__":
    calculate_trades()
