from sqlalchemy import MetaData, Table

from shared.postgres.model_mapping import MODEL_MAP
from shared.postgres.table_types import TableType


def table_factory(metadata: MetaData, type: TableType, **kwargs) -> Table:
    """Create a SQLAlchemy table based on the table type and details.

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

    return model_class.create_table_object(metadata, **kwargs)
