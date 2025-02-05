from sqlalchemy import MetaData, Table, Column, Integer, Float

OHLCV_DATA_MODEL = [
    Column("timestamp", Integer, primary_key=True),
    Column("open", Float),
    Column("high", Float),
    Column("low", Float),
    Column("close", Float),
    Column("volume", Float),
]

# TODO : improve this with dedicated objects to represent the table type and other infos.
def table_factory(metadata: MetaData, type: str, details_dict: dict, columns: list) -> Table:
    if type == "historical_ohlcv_data":
        table_name = f"historical_ohlcv.{details_dict['exchange']}.{details_dict['symbol']}"
        return Table(
            table_name,
            metadata,
            *OHLCV_DATA_MODEL
        )
