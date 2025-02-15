from sqlalchemy import Integer, Float

OHLCV_MODEL = [
    ("timestamp", Integer, True),
    ("open", Float, False),
    ("high", Float, False),
    ("low", Float, False),
    ("close", Float, False),
    ("volume", Float, False)
]
