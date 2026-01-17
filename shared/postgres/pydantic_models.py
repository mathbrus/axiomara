from datetime import datetime
from typing import Any, ClassVar, List, Optional, Union, get_args, get_origin

from pydantic import BaseModel
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    Integer,
    MetaData,
    String,
    Table,
)

from shared.postgres.table_types import TableType


class SQLAlchemyConfig:
    """Configuration for SQLAlchemy columns."""

    def __init__(
        self,
        primary_key: bool = False,
        foreign_key: Optional[str] = None,
        nullable: bool = True,
        index: bool = False,
        unique: bool = False,
    ):
        """Initialize SQLAlchemy column configuration.

        Args:
        ----
            primary_key: Whether this column is a primary key.
            foreign_key: Name of the referenced table if this is a foreign key.
            nullable: Whether this column can contain NULL values.
            index: Whether to create an index for this column.
            unique: Whether this column should have a unique constraint.

        """
        self.primary_key = primary_key
        self.foreign_key = foreign_key
        self.nullable = nullable
        self.index = index
        self.unique = unique


class DBModel(BaseModel):
    """Base model with functionality to generate SQLAlchemy tables."""

    # Class variables to control table generation
    __table_type__: ClassVar[TableType]

    # Dictionary mapping Pydantic types to SQLAlchemy types
    __sa_type_mapping__ = {
        int: Integer,
        float: Float,
        str: String,
        datetime: DateTime,
        bool: Boolean,
    }

    @classmethod
    def get_table_name(cls) -> str:
        """Generate a table name based on the model type and details.

        Each model should override this with specific naming logic.
        """
        raise NotImplementedError("Subclasses must implement get_table_name")

    @classmethod
    def _get_base_type(cls, field_type: Any) -> Any:
        """Extract the base type from Optional or Union types."""
        origin = get_origin(field_type)
        if origin in (Optional, Union):
            # Get the first non-None type from the Union
            args = get_args(field_type)
            for arg in args:
                if arg is not type(None):  # Skip None type
                    return arg
        return field_type

    @classmethod
    def create_table_object(cls, metadata: MetaData, **kwargs) -> Table:
        """Create a SQLAlchemy Table instance from this model."""
        table_name = cls.get_table_name(**kwargs)

        columns = []

        # Process each field to create appropriate SQLAlchemy Column objects
        for field_name, field in cls.model_fields.items():
            # Get the field type and handle Optional/Union
            field_type = cls._get_base_type(field.annotation)

            # Get SQLAlchemy configs from field info, if any
            field_info = field.json_schema_extra or {}
            sa_config = field_info.get("sa", SQLAlchemyConfig())

            # Convert Pydantic type to SQLAlchemy type
            sa_type = cls.__sa_type_mapping__[field_type]

            # Create the column with the appropriate configuration
            column = Column(
                field_name,
                sa_type,
                primary_key=sa_config.primary_key,
                nullable=sa_config.nullable,
                index=sa_config.index,
                unique=sa_config.unique,
            )

            columns.append(column)

        return Table(table_name, metadata, *columns)

    @classmethod
    def get_column_names(cls) -> List[str]:
        """Return a list of column names for this model."""
        return list(cls.model_fields.keys())
