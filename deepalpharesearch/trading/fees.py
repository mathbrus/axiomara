from deepalpharesearch.trading.enums import FeeType

FEES = {
    "binance": {
        FeeType.MAKER: 0.001,
        FeeType.TAKER: 0.001,
    },
    "coinbase": {
        FeeType.MAKER: 0.004,
        FeeType.TAKER: 0.006,
    },
    "kraken": {
        FeeType.MAKER: 0.0016,
        FeeType.TAKER: 0.0026,
    },
    "kucoin": {
        FeeType.MAKER: 0.001,
        FeeType.TAKER: 0.001,
    },
    "bybit": {
        FeeType.MAKER: 0.001,
        FeeType.TAKER: 0.001,
    },
    "OKX": {
        FeeType.MAKER: 0.0008,
        FeeType.TAKER: 0.001,
    },
    "bitfinex": {
        FeeType.MAKER: 0.001,
        FeeType.TAKER: 0.001,
    },
}
