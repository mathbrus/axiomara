from typing import Union, Dict

from sqlalchemy import MetaData, Table, Column, Integer, Float

from deepalpharesearch.data.db.enums import TableType
from deepalpharesearch.data.db.models import OHLCV_MODEL, PERFORMANCE_MODEL
from deepalpharesearch.data.db.table_names import TableNameHandler

def _column_factory(name: str, type: Union[Integer, Float], primary_key: bool) -> Column:
    return Column(name, type, primary_key=primary_key)


def table_factory(metadata: MetaData, type: TableType, details_dict: Dict[str, str]) -> Table:
    if type == TableType.OHLCV:
        table_name = TableNameHandler.get_table_name(type, details_dict)
        return Table(
            table_name,
            metadata,
            *[_column_factory(*col) for col in OHLCV_MODEL]
        )
    if type == TableType.PERFORMANCE:
        table_name = TableNameHandler.get_table_name(type, details_dict)
        return Table(
            table_name,
            metadata,
            *[_column_factory(*col) for col in PERFORMANCE_MODEL]
        )