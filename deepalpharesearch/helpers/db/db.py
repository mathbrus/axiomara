import logging
from typing import Any

import pandas as pd
from sqlalchemy import MetaData, Table, create_engine, insert, update
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from deepalpharesearch.helpers.db.config import DB_URL_ASYNC, DB_URL_SYNC
from shared.db_utils import MODEL_MAP, table_factory
from shared.models import TableType

logger = logging.getLogger(__name__)


class Database:
    """
    Database management class for handling database operations.

    This class provides methods for creating, reading, updating, and deleting data
    in the database, supporting both synchronous and asynchronous operations. It
    uses SQLAlchemy for database interactions and includes data validation through
    Pydantic models.

    Attributes
    ----------
        asynchronous: Whether to use asynchronous database operations.
        engine: The SQLAlchemy engine instance.
        metadata: The SQLAlchemy metadata instance.
        initialised_tables: Dictionary of initialized tables for async operations.
    """

    def __init__(self, asynchronous: bool = False) -> None:
        """
        Initialize the database engine and session factory.

        Args:
        ----
            asynchronous: Whether to use asynchronous operations. Defaults to False.

        Note:
        ----
            When asynchronous is True, the engine is created with async support
            and tables are initialized lazily. When False, a standard synchronous
            engine is used.
        """
        self.asynchronous = asynchronous

        if self.asynchronous:
            self.engine = create_async_engine(DB_URL_ASYNC, echo=False)
            self.initialised_tables = {}
        else:
            self.engine = create_engine(DB_URL_SYNC, echo=False)
        self.metadata = MetaData()

    def _reflect_table(self, name: str) -> Table:
        """
        Reflect a table from the database.

        This method loads the table structure from the database into a
        SQLAlchemy Table object.

        Args:
        ----
            name: The name of the table to reflect.

        Returns:
        -------
            The reflected SQLAlchemy Table object.

        Raises:
        ------
            sqlalchemy.exc.NoSuchTableError: If the table doesn't exist.
        """
        return Table(name, self.metadata, autoload_with=self.engine)

    def maybe_create_table(self, table_type: TableType, **kwargs) -> None:
        """
        Create a table if it doesn't exist.

        This method creates a table based on the specified type and
        additional arguments, but only if it doesn't already exist.

        Args:
        ----
            table_type: The type of table to create.
            **kwargs: Additional arguments needed for table creation,
                such as exchange and pair for OHLCV tables.

        Note:
        ----
            The table creation is idempotent - it won't fail if the
            table already exists.
        """
        table = table_factory(metadata=self.metadata, type=table_type, **kwargs)
        table.create(self.engine, checkfirst=True)

    async def create_ohlcv_tables_async(self, exchanges: list, pairs: list) -> None:
        """
        Create OHLCV tables in the database.

        This method creates tables for storing OHLCV data for each
        exchange and pair combination. It's used before inserting
        data in asynchronous mode.

        Args:
        ----
            exchanges: List of exchange names.
            pairs: List of trading pairs.

        Note:
        ----
            The tables are created with checkfirst=True to avoid
            errors if they already exist.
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
        """
        Insert a Pandas dataframe into a specified OHLCV table.

        This method validates the data using Pydantic models before
        inserting it into the database.

        Args:
        ----
            data: The Pandas dataframe to insert.
            exchange: The exchange of the table to insert into.
            pair: The pair of the table to insert into.

        Raises:
        ------
            AssertionError: If the database engine is not asynchronous.
            ValidationError: If the data doesn't match the Pydantic model schema.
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
        """
        Insert a Pandas dataframe into a specified table.

        This method validates the data using Pydantic models before
        inserting it into the database.

        Args:
        ----
            table_type: The type of table to insert into.
            data: The Pandas dataframe to insert.
            **kwargs: Additional arguments needed for table name generation.

        Raises:
        ------
            AssertionError: If the database engine is asynchronous.
            ValidationError: If the data doesn't match the Pydantic model schema.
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
        """
        Read a Pandas dataframe from a specified table.

        This method reads data from the specified table and returns it
        as a Pandas DataFrame. It supports optional filtering through
        a WHERE clause.

        Args:
        ----
            table_type: The type of table to read from.
            where_clause: The WHERE clause to apply to the query. Defaults to None.
            **kwargs: Additional arguments needed for table name generation.

        Returns:
        -------
            The data from the table.

        Raises:
        ------
            sqlalchemy.exc.ProgrammingError: If the table does not exist.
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
        """
        Execute a generic insert operation using SQLAlchemy.

        This method validates the data using Pydantic models before
        inserting it into the database.

        Args:
        ----
            table_type: The type of table to insert into.
            values: Dictionary of column names and values to insert.
            **kwargs: Additional arguments needed for table name generation.

        Raises:
        ------
            ValidationError: If the data doesn't match the Pydantic model schema.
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
        """
        Execute a generic update operation using SQLAlchemy.

        This method validates the update values using Pydantic models
        before applying them to the database.

        Args:
        ----
            table_type: The type of table to update.
            where_clause: Dictionary of column names and values for the WHERE clause.
            values: Dictionary of column names and values to update.
            **kwargs: Additional arguments needed for table name generation.

        Raises:
        ------
            ValidationError: If the update values don't match the Pydantic model schema.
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
