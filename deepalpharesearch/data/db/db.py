import pandas as pd
from logging import Logger
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import insert, MetaData
from typing import Dict, Any

from deepalpharesearch.data.db.config import DATABASE_URL
from deepalpharesearch.data.db.enums import TableType
from deepalpharesearch.data.db.utils import table_factory

class Database:
    def __init__(self, logger: Logger, config: Dict[str, Any]) -> None:
        """Initialize the async database engine and session factory."""
        self.engine = create_async_engine(DATABASE_URL, echo=False)
        self.SessionLocal = sessionmaker(self.engine, class_=AsyncSession, expire_on_commit=False)
        self.logger = logger
        self.config = config

        self.metadata = MetaData()
        self.ohlcv_tables = {}

    async def initialise(self) -> None:
        for exchange in self.config["download_data"]["exchanges"]:
            self.ohlcv_tables[exchange] = {}  # Find a nicer way to do this
            for pair in self.config["download_data"]["pairs"]:
                self.ohlcv_tables[exchange][pair] = table_factory(
                    metadata=self.metadata,
                    type=TableType.OHLCV,
                    details_dict={"exchange": exchange, "pair": pair}
                )
        async with self.engine.begin() as conn:
            await conn.run_sync(self.metadata.create_all)


    async def insert_ohlcv_table(self, exchange: str, pair: str, data: pd.DataFrame) -> None:
        """Insert OHLCV data."""

        table = self.ohlcv_tables[exchange][pair]
        data_as_dict = data.to_dict(orient="records")
        async with self.SessionLocal() as session:
            stmt = insert(table)
            await session.execute(stmt, data_as_dict)
            await session.commit()
            self.logger.debug(f"Inserted OHLCV table for '{exchange}' & '{pair}'.")


    async def close(self) -> None:
        """Dispose of the database engine."""
        await self.engine.dispose()
