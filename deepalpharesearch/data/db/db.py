import logging
import pandas as pd
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import insert, create_engine, MetaData
from typing import Any

from deepalpharesearch.data.db.config import DATABASE_URL
from deepalpharesearch.data.db.enums import TableType
from deepalpharesearch.data.db.utils import table_factory


logger = logging.getLogger(__name__)

class Database:
    def __init__(self, asynchronous: bool=False) -> None:
        """Initialize the database engine and session factory."""
        if asynchronous:
            self.engine = create_async_engine(DATABASE_URL, echo=False)
            self.SessionLocal = sessionmaker(self.engine, class_=AsyncSession, expire_on_commit=False)
        else:
            self.engine = create_engine(DATABASE_URL, echo=False)
            self.SessionLocal = sessionmaker(self.engine, expire_on_commit=False)
        self.metadata = MetaData()

    async def insert_table(self, table_type: TableType, details_dict: dict[str, Any], data: pd.DataFrame) -> None:
        """Insert data into a specified table."""
        assert self.asynchronous, "Database engine is not asynchronous. Please set asynchronous=True in the constructor."

        data_as_dict = data.to_dict(orient="records")

        try:
            async with self.SessionLocal() as session:
                table = table_factory(
                            metadata=self.metadata,
                            type=table_type,
                            details_dict=details_dict
                        )

                # Create the table if it doesn't exist
                await session.run_sync(table.create(self.engine, checkfirst=True))

                stmt = insert(table)

                # Insert data
                await session.execute(stmt, data_as_dict)
                await session.commit()

                logger.debug(f"Inserted {table_type} table for '{details_dict}'.")
        finally:
            await self.engine.dispose()


    def insert_table(self, table_type: TableType, details_dict: dict[str, Any], data: pd.DataFrame) -> None:
        """Insert data into a specified table."""
        assert not self.asynchronous, "Database engine is asynchronous. Please set asynchronous=False in the constructor."

        data_as_dict = data.to_dict(orient="records")

        try:
            with self.SessionLocal() as session:
                table = table_factory(
                    metadata=self.metadata,
                    type=table_type,
                    details_dict=details_dict
                )

                # Create the table if it doesn't exist
                table.create(self.engine, checkfirst=True)

                stmt = insert(table)
                session.execute(stmt, data_as_dict)
                session.commit()

                logger.debug(f"Inserted {table_type} table for '{details_dict}'.")
        finally:
            self.engine.dispose()
