from sqlalchemy import Engine, MetaData, Table, create_engine

from shared.postgres.config import DB_URL_SYNC
from shared.postgres.model_mapping import MODEL_MAP
from shared.postgres.table_types import TableType


def get_database_engine() -> Engine:
    """Get the database engine.

    Returns
    -------
        The database engine.

    """
    return create_engine(DB_URL_SYNC, echo=False)


def get_database_metadata() -> MetaData:
    """Get the database metadata.

    Returns
    -------
        The database metadata.

    """
    return MetaData()


def table_factory(metadata: MetaData, type: TableType, **kwargs) -> Table:
    """Get or create a SQLAlchemy table object based on the table type and details.

    Uses Pydantic models for table definition.

    Args:
    ----
        metadata: SQLAlchemy MetaData object to which the table will be bound.
        type: The type of table to create.
        **kwargs: Additional kw arguments passed to the model's table creation method.

    Returns:
    -------
        The created SQLAlchemy Table object.

    Raises:
    ------
        ValueError: If the table type is unknown or not supported.

    """
    model_class = MODEL_MAP.get(type)
    if not model_class:
        raise ValueError(f"Unknown table type: {type}")

    table_name = model_class.get_table_name(**kwargs)
    if table_name in metadata.tables:
        return metadata.tables[table_name]

    return model_class.create_table_object(metadata, **kwargs)
