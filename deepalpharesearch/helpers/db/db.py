import logging
import pandas as pd
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import create_async_engine, AsyncEngine
from sqlalchemy import insert, create_engine, MetaData, update, Table
from typing import Any

from shared.config_parser import Config
from shared.models import TableType
from shared.db_utils import table_factory, MODEL_MAP

logger = logging.getLogger(__name__)

class Database:
    def __init__(self, asynchronous: bool = False) -> None:
        """Initialize the database engine and session factory."""
        self.asynchronous = asynchronous
        self.config = Config()
        
        if self.asynchronous:
            self.engine = create_async_engine(
                self.config.database_url(asynchronous=True), 
                echo=False
            )
            self.initialised_tables = {}
        else:
            self.engine = create_engine(
                self.config.database_url(), 
                echo=False
            )
        self.metadata = MetaData()

    def _reflect_table(self, name: str) -> Table:
        """Reflect a table from the database."""
        return Table(name, self.metadata, autoload_with=self.engine)

    def maybe_create_table(self, table_type: TableType, details_dict: dict[str, Any]) -> None:
        """Create a table if it doesn't exist."""
        table = table_factory(
            metadata=self.metadata,
            type=table_type,
            details_dict=details_dict
        )
        table.create(self.engine, checkfirst=True)

    async def create_ohlcv_tables_async(self, exchanges: list, pairs: list) -> None:
        """Create OHLCV tables in the database. Used before inserting tables in asynchronous mode."""
        for exchange in exchanges:
            self.initialised_tables[exchange] = {}
            for pair in pairs:
                self.initialised_tables[exchange][pair] = table_factory(
                    metadata=self.metadata,
                    type=TableType.OHLCV,
                    details_dict={"exchange": exchange, "pair": pair}
                )
        async with self.engine.begin() as conn:
            await conn.run_sync(self.metadata.create_all, checkfirst=True)

    async def insert_dataframe_to_table_async(self, table_type: TableType, details_dict: dict[str, Any], data: pd.DataFrame) -> None:
        """Insert a Pandas dataframe into a specified table."""
        assert self.asynchronous, "Database engine is not asynchronous. Please set asynchronous=True in the constructor."

        # Get the corresponding model class
        model_class = MODEL_MAP.get(table_type)
        
        # Validate data using Pydantic
        validated_records = []
        for record in data.to_dict(orient="records"):
            # Validate each record using the Pydantic model
            validated_record = model_class(**record).model_dump()
            validated_records.append(validated_record)

        async with self.engine.begin() as conn:
            stmt = insert(self.initialised_tables[details_dict['exchange']][details_dict['pair']])
            await conn.execute(stmt, validated_records)
            await conn.commit()

            logger.debug(f"Inserted {table_type} table for '{details_dict}'.")

    def insert_dataframe_to_table(self, table_type: TableType, details_dict: dict[str, Any], data: pd.DataFrame) -> None:
        """Insert a Pandas dataframe into a specified table."""
        assert not self.asynchronous, "Database engine is asynchronous. Please set asynchronous=False in the constructor."

        # Get the corresponding model class
        model_class = MODEL_MAP.get(table_type)
        
        # Validate data using Pydantic
        validated_records = []
        for record in data.to_dict(orient="records"):
            # Validate each record using the Pydantic model
            validated_record = model_class(**record).model_dump()
            validated_records.append(validated_record)

        with self.engine.begin() as conn:
            table = table_factory(
                metadata=self.metadata,
                type=table_type,
                details_dict=details_dict
            )

            # Create the table if it doesn't exist
            table.create(self.engine, checkfirst=True)

            stmt = insert(table)
            conn.execute(stmt, validated_records)
            conn.commit()

            logger.debug(f"Inserted {table_type} table for '{details_dict}'.")

    def read_dataframe_from_table(self, table_type: TableType, details_dict: dict[str, Any], where_clause: str = None) -> pd.DataFrame:
        """Read a Pandas dataframe from a specified table."""
        
        # Get the corresponding model class
        model_class = MODEL_MAP.get(table_type)

        query = f"SELECT * FROM '{model_class.get_table_name(details_dict)}'"
        if where_clause:
            query += f' WHERE {where_clause}'

        # This is a hack to make the code work with both synchronous and asynchronous engines
        if isinstance(self.engine, AsyncEngine):
            engine = create_engine(self.config.database_url(), echo=False)
        else:
            engine = self.engine

        try:
            data = pd.read_sql(query, engine)
        except OperationalError as e:
            logger.debug(f"Table {model_class.get_table_name(details_dict)} does not (yet)exist : {e}.")
            return None

        return data

    def insert_into_table(self, table_type: TableType, details_dict: dict[str, Any], values: dict[str, Any]) -> None:
        """
        Execute a generic insert operation using SQLAlchemy.
        
        Args:
            table_type: The type of table to insert into
            details_dict: Dictionary containing table-specific details if needed for the table_factory
            values: Dictionary of column names and values to insert
        """
        # Get the corresponding model class
        model_class = MODEL_MAP.get(table_type)
        
        # Validate data using Pydantic
        validated_record = model_class(**values).model_dump()

        table = self._reflect_table(model_class.get_table_name(details_dict))
        stmt = insert(table).values(**validated_record)

        with self.engine.begin() as conn:
            conn.execute(stmt)
            logger.debug(f"Inserted into {table_type} table for '{details_dict}'.")

    def update_table(self, table_type: TableType, details_dict: dict[str, Any], values: dict[str, Any]) -> None:
        """
        Execute a generic update operation using SQLAlchemy.
        
        Args:
            table_type: The type of table to update
            details_dict: Dictionary containing table-specific details if needed for the table_factory
            values: Dictionary of column names and values to update (can be a subset of fields)
        """
        # Get the corresponding model class
        model_class = MODEL_MAP.get(table_type)
        
        # Create a partial model with only the fields we want to update
        # model_construct bypasses validation and is meant for partial updates
        partial_model = model_class.model_construct(**values)
        validated_record = partial_model.model_dump(exclude_unset=True)

        table = self._reflect_table(model_class.get_table_name(details_dict))

        # Extract the where clause from details_dict
        where_clause = {}
        for key, value in details_dict.items():
            if key not in ['exchange', 'pair']:  # Skip table-specific details
                where_clause[key] = value

        stmt = update(table).where(
            *[getattr(table.c, key) == value for key, value in where_clause.items()]
        ).values(**validated_record)

        with self.engine.begin() as conn:
            conn.execute(stmt)
            logger.debug(f"Updated {table_type} table for '{details_dict}'.")
