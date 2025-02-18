import logging
import pandas as pd

from deepalpharesearch.data.db.db import Database
from deepalpharesearch.data.path_handler import PathHandler
from deepalpharesearch.data.utils import maybe_create_path


logger = logging.getLogger(__name__)

class DataHandler:
    def __init__(self, config: dict, db: bool = False) -> None:
        self.config = config
        if db:
            self.database = Database(logger, self.config)


    def load_ohlcv_file(self):
        pass

    # TODO : make this async
    def persist_ohlcv_to_file(self, exchange: str, pair: str, pdf: pd.DataFrame) -> None:
        csv_path = maybe_create_path(PathHandler.ohlcv_file(exchange, pair))
        pdf.to_csv(csv_path, index=False)

    def load_ohlcv_table(self):
        pass

    async def insert_ohlcv_table(self, exchange: str, pair: str, pdf: pd.DataFrame) -> None:
        await self.database.insert_ohlcv_table(exchange, pair, pdf)
