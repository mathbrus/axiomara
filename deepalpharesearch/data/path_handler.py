from pathlib import Path

from deepalpharesearch.config import CONFIG
from deepalpharesearch.data.db.enums import TableType


class PathHandler:
    DATA_DIR = Path(CONFIG["data"]["data_dir"])

    @staticmethod
    def ohlcv_file(exchange: str, pair: str) -> Path:
        return PathHandler.DATA_DIR / "csv" / f"{exchange}" / f"{pair.replace("/", "-")}.csv"


    @staticmethod
    def ohlcv_table(exchange: str, pair: str) -> Path:
        return f"{TableType.OHLCV}.{exchange}.{pair}"
    
    @staticmethod
    def performance_table(experiment_id: str, trial_id: str) -> Path:
        return f"{TableType.PERFORMANCE}.{experiment_id}.{trial_id}"

