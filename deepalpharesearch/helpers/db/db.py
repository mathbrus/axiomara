import logging
import pandas as pd
from sqlalchemy.ext.asyncio import create_async_engine, AsyncEngine
from sqlalchemy import insert, create_engine, MetaData, update, Table
from typing import Any

from helpers.db.config import DB_URL_SYNC, DB_URL_ASYNC
from shared.models import TableType
from shared.db_utils import table_factory, MODEL_MAP

logger = logging.getLogger(__name__)


class Database:
    """Database management class for handling database operations.

    This class provides methods for creating, reading, updating, and deleting data
    in the database, supporting both synchronous and asynchronous operations.
    """

    def __init__(self, asynchronous: bool = False) -> None:
        """Initialize the database engine and session factory."""
        self.asynchronous = asynchronous

        if self.asynchronous:
            self.engine = create_async_engine(DB_URL_ASYNC, echo=False)
            self.initialised_tables = {}
        else:
            self.engine = create_engine(DB_URL_SYNC, echo=False)
        self.metadata = MetaData()

    def _reflect_table(self, name: str) -> Table:
        """Reflect a table from the database."""
        return Table(name, self.metadata, autoload_with=self.engine)

    def maybe_create_table(self, table_type: TableType, **kwargs) -> None:
        """Create a table if it doesn't exist."""
        table = table_factory(metadata=self.metadata, type=table_type, **kwargs)
        table.create(self.engine, checkfirst=True)

    async def create_ohlcv_tables_async(self, exchanges: list, pairs: list) -> None:
        """Create OHLCV tables in the database.
        Used before inserting tables in asynchronous mode.
        """
        for exchange in exchanges:
            self.initialised_tables[exchange] = {}
            for pair in pairs:
                self.initialised_tables[exchange][pair] = table_factory(
                    metadata=self.metadata,
                    type=TableType.OHLCV,
                    exchange=exchange,
                    pair=pair,
                )
        async with self.engine.begin() as conn:
            await conn.run_sync(self.metadata.create_all, checkfirst=True)

    async def insert_ohlcv_dataframe_to_table_async(
        self, data: pd.DataFrame, exchange: str, pair: str
    ) -> None:
        """Insert a Pandas dataframe into a specified table.

        Args:
        ----
            data: The Pandas dataframe to insert
            exchange: The exchange of the table to insert into
            pair: The pair of the table to insert into

        """
        assert self.asynchronous, (
            "Database engine is not asynchronous. "
            "Please set asynchronous=True in the constructor."
        )

        # Get the corresponding model class
        model_class = MODEL_MAP.get(TableType.OHLCV)

        # Validate data using Pydantic
        validated_records = []
        for record in data.to_dict(orient="records"):
            # Validate each record using the Pydantic model
            validated_record = model_class(**record).model_dump()
            validated_records.append(validated_record)

        async with self.engine.begin() as conn:
            stmt = insert(self.initialised_tables[exchange][pair])
            await conn.execute(stmt, validated_records)
            await conn.commit()

            logger.debug(f"Inserted OHLCV table for {exchange} and {pair}.")

    def insert_dataframe_to_table(
        self, table_type: TableType, data: pd.DataFrame, **kwargs
    ) -> None:
        """Insert a Pandas dataframe into a specified table.

        Args:
        ----
            table_type: The type of table to insert into
            data: The Pandas dataframe to insert
            **kwargs: Additional arguments needed for table name generation

        """
        assert not self.asynchronous, (
            "Database engine is asynchronous. "
            "Please set asynchronous=False in the constructor."
        )

        # Get the corresponding model class
        model_class = MODEL_MAP.get(table_type)

        # Validate data using Pydantic
        validated_records = []
        for record in data.to_dict(orient="records"):
            # Validate each record using the Pydantic model
            validated_record = model_class(**record).model_dump()
            validated_records.append(validated_record)

        with self.engine.begin() as conn:
            table = table_factory(metadata=self.metadata, type=table_type, **kwargs)

            # Create the table if it doesn't exist
            table.create(self.engine, checkfirst=True)

            stmt = insert(table)
            conn.execute(stmt, validated_records)
            conn.commit()

            logger.debug(f"Inserted {table_type} table for {kwargs}.")

    def read_dataframe_from_table(
        self, table_type: TableType, where_clause: str = None, **kwargs
    ) -> pd.DataFrame:
        """Read a Pandas dataframe from a specified table.

        Args:
        ----
            table_type: The type of table to read from
            where_clause: The where clause to apply to the query
            **kwargs: Additional arguments needed for table name generation

        Returns:
        -------
            pd.DataFrame: The data from the table

        Raises:
        ------
            sqlalchemy.exc.ProgrammingError: If the table does not exist

        """
        # Get the corresponding model class
        model_class = MODEL_MAP.get(table_type)
        table_name = model_class.get_table_name(**kwargs)

        query = f'SELECT * FROM "{table_name}"'
        if where_clause:
            query += f" WHERE {where_clause}"

        # This is a hack to make the code work with both sync and async engines
        if isinstance(self.engine, AsyncEngine):
            engine = create_engine(DB_URL_SYNC, echo=False)
        else:
            engine = self.engine

        return pd.read_sql(query, engine)

    def insert_into_table(
        self, table_type: TableType, values: dict[str, Any], **kwargs
    ) -> None:
        """Execute a generic insert operation using SQLAlchemy.

        Args:
        ----
            table_type: The type of table to insert into
            values: Dictionary of column names and values to insert
            **kwargs: Additional arguments needed for table name generation

        """
        # Get the corresponding model class
        model_class = MODEL_MAP.get(table_type)

        # Validate data using Pydantic
        validated_record = model_class(**values).model_dump()

        table = self._reflect_table(model_class.get_table_name(**kwargs))
        stmt = insert(table).values(**validated_record)

        with self.engine.begin() as conn:
            conn.execute(stmt)
            logger.debug(f"Inserted into {table_type} table for {kwargs}.")

    def update_table(
        self,
        table_type: TableType,
        where_clause: dict[str, Any],
        values: dict[str, Any],
        **kwargs,
    ) -> None:
        """Execute a generic update operation using SQLAlchemy.

        Args:
        ----
            table_type: The type of table to update
            values: Dictionary of column names and values
                to update (can be a subset of fields)
            where_clause : content of SQL where clause
            **kwargs: Additional arguments needed for
                table name generation and where clause

        """
        # Get the corresponding model class
        model_class = MODEL_MAP.get(table_type)

        # Create a partial model with only the fields we want to update
        # model_construct bypasses validation and is meant for partial updates
        partial_model = model_class.model_construct(**values)
        validated_record = partial_model.model_dump(exclude_unset=True)

        table = self._reflect_table(model_class.get_table_name(**kwargs))

        stmt = (
            update(table)
            .where(
                *[getattr(table.c, key) == value for key, value in where_clause.items()]
            )
            .values(**validated_record)
        )

        with self.engine.begin() as conn:
            conn.execute(stmt)
            logger.debug(f"Updated {table_type} table.")
