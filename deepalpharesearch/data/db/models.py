from sqlalchemy import Integer, Float

OHLCV_MODEL = [
    ("timestamp", Integer, True),
    ("open", Float, False),
    ("high", Float, False),
    ("low", Float, False),
    ("close", Float, False),
    ("volume", Float, False)
]

PERFORMANCE_MODEL = [
    ("timestamp", Integer, True),
    ("roi", Float, False),
    ("net_profit", Float, False),
    ("portfolio_value", Float, False),
]
