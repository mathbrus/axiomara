from deepalpharesearch.trading.enums import TradingFeeType

TRADING_FEES = {
    "binance": {
        TradingFeeType.MAKER: 0.001,
        TradingFeeType.TAKER: 0.001,
    },
    "coinbase": {
        TradingFeeType.MAKER: 0.004,
        TradingFeeType.TAKER: 0.006,
    },
    "kraken": {
        TradingFeeType.MAKER: 0.0016,
        TradingFeeType.TAKER: 0.0026,
    },
    "kucoin": {
        TradingFeeType.MAKER: 0.001,
        TradingFeeType.TAKER: 0.001,
    },
    "bybit": {
        TradingFeeType.MAKER: 0.001,
        TradingFeeType.TAKER: 0.001,
    },
    "OKX": {
        TradingFeeType.MAKER: 0.0008,
        TradingFeeType.TAKER: 0.001,
    },
    "bitfinex": {
        TradingFeeType.MAKER: 0.001,
        TradingFeeType.TAKER: 0.001,
    },
}

WITHDRAWAL_FEES = {
    "binance": {
        "BTC": 0.0002,
        "ETH": 0.001,
        "USDT": 5.0,
        "SOL": 0.01,
        "LTC": 0.001,
        "XRP": 0.02,
    },
    "coinbase": {
        "BTC": 0.0005,
        "ETH": 0.003,
        "USDT": 5.0,
        "SOL": 0.01,
    },
    "kraken": {
        "BTC": 0.00015,
        "ETH": 0.002,
        "USDT": 5.0,
        "SOL": 0.01,
        "LTC": 0.001,
        "XRP": 0.02,
    },
    "kucoin": {
        "BTC": 0.0005,
        "ETH": 0.002,
        "USDT": 5.0,
        "SOL": 0.01,
        "LTC": 0.001,
        "XRP": 0.1,
    },
    "bybit": {
        "BTC": 0.0002,
        "ETH": 0.001,
        "USDT": 5.0,
        "SOL": 0.01,
    },
    "OKX": {
        "BTC": 0.0002,
        "ETH": 0.001,
        "USDT": 5.0,
        "SOL": 0.01,
        "LTC": 0.001,
        "XRP": 0.02,
    },
    "bitfinex": {
        "BTC": 0.0004,
        "ETH": 0.002,
        "USDT": 5.0,
        "SOL": 0.02,
        "LTC": 0.001,
        "XRP": 0.1,
    },
}

NETWORK_FEES = {
    "BTC": 0.0001,  # ~ $6–8 depending on mempool
    "ETH": 0.003,  # ~ $10–12 gas on ETH mainnet
    "USDT": 0.003,
    "SOL": 0.000005,  # practically zero
    "LTC": 0.001,  # ~ $0.10
    "XRP": 0.02,  # ~ $0.01–$0.02
}
