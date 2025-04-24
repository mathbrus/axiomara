from deepalpharesearch.config import CONFIG
DATABASE_URL = f"sqlite:///{CONFIG['data']['data_dir']}/db/deepalpharesearch.db"
DATABASE_URL_ASYNC = f"sqlite+aiosqlite:///{CONFIG['data']['data_dir']}/db/deepalpharesearch.db"