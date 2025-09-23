import logging
from typing import Any

from sqlalchemy import Engine, MetaData, insert, update, select

from shared.postgres.utils import table_factory, build_where_conditions
from shared.postgres.model_mapping import MODEL_MAP
from shared.postgres.table_types import TableType

logger = logging.getLogger(__name__)


def maybe_create_table(
    engine: Engine, metadata: MetaData, table_type: TableType
) -> None:
    """Create a table if it doesn't exist.

    This method creates a table based on the specified type and
    additional arguments, but only if it doesn't already exist.

    Args:
    ----
        engine: The database engine to use for the query.
        metadata: The database metadata.
        table_type: The type of table to create.

    """
    table = table_factory(metadata=metadata, type=table_type)
    table.create(engine, checkfirst=True)


def read_from_table(
    table_type: TableType,
    engine: Engine,
    metadata: MetaData,
    filters: dict[str, Any] | None = None,
    **kwargs,
) -> list[Any]:
    """Read from a specified table.

    This method reads data from the specified table and returns all rows.
    It supports optional filtering through column-value pairs.

    Args:
    ----
        table_type: The type of table to read from.
        engine: The database engine to use for the query.
        metadata: The database metadata.
        filters: Dictionary of column names and values for filtering
            (e.g., {"experiment_id": "exp_123", "status": "completed"}).
            Defaults to None.
        **kwargs: Additional arguments needed for table name generation.

    Returns:
    -------
        The rows from the table.

    """
    table = table_factory(metadata=metadata, type=table_type, **kwargs)

    # Build the query using SQLAlchemy select
    stmt = select(table)

    # Apply filters if provided
    where_conditions = build_where_conditions(table, filters)
    for condition in where_conditions:
        stmt = stmt.where(condition)

    # Execute the query using SQLAlchemy
    with engine.connect() as conn:
        result = conn.execute(stmt)
        rows = result.fetchall()

    return rows


def read_dataframe_from_table(
    table_type: TableType,
    engine: Engine,
    metadata: MetaData,
    filters: dict[str, Any] | None = None,
    **kwargs,
) -> Any:  # We use Any here to avoid issues in the API that doesn't have pandas.
    """Read a Pandas dataframe from a specified table.

    This method reads data from the specified table and returns it
    as a Pandas DataFrame. It supports optional filtering through
    column-value pairs.

    Args:
    ----
        table_type: The type of table to read from.
        engine: The database engine to use for the query.
        metadata: The database metadata.
        filters: Dictionary of column names and values for filtering
            (e.g., {"experiment_id": "exp_123", "status": "completed"}).
            Defaults to None.
        **kwargs: Additional arguments needed for table name generation.

    Returns:
    -------
        The data from the table as a Pandas DataFrame.

    """
    # We import pd here to avoid issues in the API that doesn't have it.
    import pandas as pd

    table = table_factory(metadata=metadata, type=table_type, **kwargs)

    # Build the query using SQLAlchemy select
    stmt = select(table)

    # Apply filters if provided
    where_conditions = build_where_conditions(table, filters)
    for condition in where_conditions:
        stmt = stmt.where(condition)

    # Execute the query using SQLAlchemy and convert to DataFrame
    return pd.read_sql(stmt, engine)


def read_row_from_table(
    table_type: TableType,
    engine: Engine,
    metadata: MetaData,
    filters: dict[str, Any] | None = None,
    **kwargs,
) -> dict[str, Any]:
    """Read from a specified table.

    This method reads data from the specified table and returns the first row
    as a dictionary. It supports optional filtering through column-value pairs.

    Args:
    ----
        table_type: The type of table to read from.
        engine: The database engine to use for the query.
        metadata: The database metadata.
        filters: Dictionary of column names and values for filtering
            (e.g., {"experiment_id": "exp_123", "status": "completed"}).
            Defaults to None.
        **kwargs: Additional arguments needed for table name generation.

    Returns:
    -------
        The first row from the table as a dictionary.

    """
    table = table_factory(metadata=metadata, type=table_type, **kwargs)

    # Build the query using SQLAlchemy select
    stmt = select(table).limit(1)

    # Apply filters if provided
    where_conditions = build_where_conditions(table, filters)
    for condition in where_conditions:
        stmt = stmt.where(condition)

    # Execute the query using SQLAlchemy
    with engine.connect() as conn:
        result = conn.execute(stmt)
        row = result.fetchone()

        if row:
            # Convert the row to a dictionary
            return dict(row._mapping)
        else:
            return {}


def insert_into_table(
    table_type: TableType,
    # We use Any for the values to avoid import issues in the API.
    values: dict[str, Any] | Any,
    engine: Engine,
    metadata: MetaData,
    **kwargs,
) -> None:
    """Insert into a specified table.

    This method validates the data using Pydantic models before
    inserting it into the database.

    Args:
    ----
        table_type: The type of table to insert into.
        values: Can be either a dictionary of column names and values or
            a Pandas dataframe to insert.
        engine: The database engine to use for the query.
        metadata: The database metadata.
        **kwargs: Additional arguments needed for table name generation.

    Raises:
    ------
        ValidationError: If the data doesn't match the Pydantic model schema.
        ValueError: If the data type is not supported.

    """
    # We import pd here to avoid issues in the API that doesn't have it.
    import pandas as pd

    # Get the corresponding model class
    model_class = MODEL_MAP.get(table_type)

    # Validate data using Pydantic
    if isinstance(values, pd.DataFrame):
        validated_records = []
        for record in values.to_dict(orient="records"):
            # Validate each record using the Pydantic model
            validated_record = model_class(**record).model_dump()
            validated_records.append(validated_record)
    elif isinstance(values, dict):
        validated_records = [model_class(**values).model_dump()]

    table = table_factory(metadata=metadata, type=table_type, **kwargs)

    # Create the table if it doesn't exist
    table.create(engine, checkfirst=True)

    stmt = insert(table)

    with engine.begin() as conn:
        conn.execute(stmt, validated_records)
        logger.debug(
            f"Inserted {len(validated_records)} row(s) into {table_type} table."
        )


def update_table(
    table_type: TableType,
    filters: dict[str, Any],
    values: dict[str, Any],
    engine: Engine,
    metadata: MetaData,
    **kwargs,
) -> None:
    """Execute a generic update operation using SQLAlchemy.

    This method validates the update values using Pydantic models
    before applying them to the database.

    Args:
    ----
        table_type: The type of table to update.
        filters: Dictionary of column names and values for filtering
            (e.g., {"experiment_id": "exp_123", "status": "completed"}).
        values: Dictionary of column names and values to update.
        engine: The database engine to use for the query.
        metadata: The database metadata.
        **kwargs: Additional arguments needed for table name generation.

    Raises:
    ------
        ValidationError: If the update values don't match the Pydantic model schema.

    """
    # Get the corresponding model class
    model_class = MODEL_MAP.get(table_type)

    # Create a partial model with only the fields we want to update
    # model_construct bypasses validation and is meant for partial updates
    partial_model = model_class.model_construct(**values)
    validated_record = partial_model.model_dump(exclude_unset=True)

    table = table_factory(metadata=metadata, type=table_type, **kwargs)

    stmt = update(table)

    where_conditions = build_where_conditions(table, filters)

    for condition in where_conditions:
        stmt = stmt.where(condition)
    stmt = stmt.values(**validated_record)

    with engine.begin() as conn:
        conn.execute(stmt)
        logger.debug(
            f"Updated {table_type} table " f"where {filters} with values: {values}."
        )
