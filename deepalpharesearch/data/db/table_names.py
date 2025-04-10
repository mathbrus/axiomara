from pathlib import Path

from deepalpharesearch.data.db.enums import TableType


class TableNameHandler:

    @staticmethod
    def _ohlcv_table(exchange: str, pair: str) -> Path:
        return f"{TableType.OHLCV.value}.{exchange}.{pair}"
    
    @staticmethod
    def _performance_table(strategy_name: str, experiment_id: str, trial_id: str) -> Path:
        return f"{strategy_name}.{experiment_id}.{trial_id}.{TableType.PERFORMANCE.value}"
    
    @staticmethod
    def get_table_name(table_type: TableType, details_dict: dict) -> str:
        if table_type == TableType.OHLCV:
            return TableNameHandler._ohlcv_table(details_dict['exchange'], details_dict['pair'])
        elif table_type == TableType.PERFORMANCE:
            return TableNameHandler._performance_table(
                details_dict['strategy_name'],
                details_dict['experiment_id'],
                details_dict['trial_id']
        )
        else:
            raise ValueError(f"Unknown table type: {table_type}")

