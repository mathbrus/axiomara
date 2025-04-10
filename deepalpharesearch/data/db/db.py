import logging
import pandas as pd
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import insert, create_engine, MetaData
from typing import Any

from deepalpharesearch.data.db.config import DATABASE_URL, DATABASE_URL_ASYNC
from deepalpharesearch.data.db.enums import TableType
from deepalpharesearch.data.db.utils import table_factory
from deepalpharesearch.data.db.table_names import TableNameHandler


logger = logging.getLogger(__name__)

class Database:
    def __init__(self, asynchronous: bool=False) -> None:
        """Initialize the database engine and session factory."""
        self.asynchronous = asynchronous
        if self.asynchronous:
            self.engine = create_async_engine(DATABASE_URL_ASYNC, echo=False)
            self.SessionLocal = sessionmaker(self.engine, class_=AsyncSession, expire_on_commit=False)
            self.initialised_tables = {}
        else:
            self.engine = create_engine(DATABASE_URL, echo=False)
            self.SessionLocal = sessionmaker(self.engine, expire_on_commit=False)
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

        data_as_dict = data.to_dict(orient="records")

        async with self.engine.begin() as conn:
            # Create the table if it doesn't exist

            stmt = insert(self.initialised_tables[details_dict['exchange']][details_dict['pair']])
            await conn.execute(stmt, data_as_dict)
            await conn.commit()

            logger.debug(f"Inserted {table_type} table for '{details_dict}'.")


    def insert_dataframe_to_table(self, table_type: TableType, details_dict: dict[str, Any], data: pd.DataFrame) -> None:
        """Insert a Pandas dataframe into a specified table."""
        assert not self.asynchronous, "Database engine is asynchronous. Please set asynchronous=False in the constructor."

        data_as_dict = data.to_dict(orient="records")

        with self.engine.begin() as conn:
            table = table_factory(
                metadata=self.metadata,
                type=table_type,
                details_dict=details_dict
            )

            # Create the table if it doesn't exist
            table.create(self.engine, checkfirst=True)

            stmt = insert(table)
            conn.execute(stmt, data_as_dict)
            conn.commit()

            logger.debug(f"Inserted {table_type} table for '{details_dict}'.")


    def read_dataframe_from_table(self, table_type: TableType, details_dict: dict[str, Any], where_clause: str = None) -> pd.DataFrame:
        """Read a Pandas dataframe from a specified table."""
        assert not self.asynchronous, "Database engine is asynchronous. Please set asynchronous=False in the constructor."
        query = f"SELECT * FROM '{TableNameHandler.get_table_name(table_type, details_dict)}'"
        if where_clause:
            query += f' WHERE {where_clause}'
        data = pd.read_sql(query, self.engine)

        return data
