import pandas as pd
from logging import Logger
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import insert, MetaData

from deepalphalogic.db.config import ASYNC_DATABASE_URL
from deepalphalogic.db.models import table_factory

class DALDatabase:
    def __init__(self, logger: Logger, config: dict) -> None:
        """Initialize the async database engine and session factory."""
        self.engine = create_async_engine(ASYNC_DATABASE_URL, echo=True)
        self.SessionLocal = sessionmaker(self.engine, class_=AsyncSession, expire_on_commit=False)
        self.logger = logger
        self.config = config

        self.metadata = MetaData()
        self.historical_ohlcv_tables = {}

    async def initialise(self) -> None:
        for exchange, symbol in zip(self.config["download_data"]["exchanges"], self.config["download_data"]["symbols"]):
            self.historical_ohlcv_tables[exchange] = {}  # Find a nicer way to do this
            self.historical_ohlcv_tables[exchange][symbol] = table_factory(
                metadata=self.metadata,
                type="historical_ohlcv_data",
                details_dict={"exchange": exchange, "symbol": symbol}
            )
        async with self.engine.begin() as conn:
            await conn.run_sync(self.metadata.create_all)

    async def insert_historical_ohlcv_data(self, exchange: str, symbol: str, data: pd.DataFrame) -> None:
        """Insert OHLCV data."""

        table = self.historical_ohlcv_tables[exchange][symbol]
        data_as_dict = data.to_dict(orient="records")
        async with self.SessionLocal() as session:
            stmt = insert(table)
            await session.execute(stmt, data_as_dict)
            await session.commit()
            self.logger.debug(f"Inserted historical OHLCV data for '{exchange}' & '{symbol}'.")

    # async def get_users(self):
    #     """Fetch all users asynchronously."""
    #     async with self.SessionLocal() as session:
    #         stmt = select(users)
    #         result = await session.execute(stmt)
    #         users_list = result.fetchall()
    #         print("Users in the database:", users_list)
    #         return users_list

    async def close(self):
        """Dispose of the database engine."""
        await self.engine.dispose()

# # Example usage
# async def main():
#     db = Database()
#     await db.insert_user("Alice", 25)
#     await db.insert_user("Bob", 30)
#     await db.get_users()
#     db.close()

# if __name__ == "__main__":
#     asyncio.run(main())
