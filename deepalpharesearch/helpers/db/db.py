import logging
import pandas as pd
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import create_async_engine, AsyncEngine
from sqlalchemy import insert, create_engine, MetaData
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

    async def create_tables(self, table_type: TableType, exchanges: list, pairs: list) -> None:
        """Create tables in the database. Used before inserting tables in asynchronous mode."""
        for exchange in exchanges:
            self.initialised_tables[exchange] = {}
            for pair in pairs:
                self.initialised_tables[exchange][pair] = table_factory(
                    metadata=self.metadata,
                    type=table_type,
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
