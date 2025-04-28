from typing import Optional, Dict, List, ClassVar, Any
from pydantic import BaseModel
from sqlalchemy import MetaData, Table, Column, Integer, Float, String

from deepalpharesearch.helpers.db.table_types import TableType


class SQLAlchemyConfig:
    """Configuration for SQLAlchemy columns"""
    def __init__(self, primary_key: bool = False, foreign_key: Optional[str] = None, 
                 nullable: bool = True, index: bool = False, unique: bool = False):
        self.primary_key = primary_key
        self.foreign_key = foreign_key
        self.nullable = nullable
        self.index = index
        self.unique = unique
    
class DBModel(BaseModel):
    """Base model with functionality to generate SQLAlchemy tables"""
    
    # Class variables to control table generation
    __table_type__: ClassVar[TableType]
    
    # Dictionary mapping Pydantic types to SQLAlchemy types
    __sa_type_mapping__ = {
        int: Integer, 
        float: Float,
        str: String
    }
    
    @classmethod
    def get_table_name(cls, details_dict: Dict[str, Any]) -> str:
        """
        Generate a table name based on the model type and details.
        Each model should override this with specific naming logic.
        """
        raise NotImplementedError("Subclasses must implement get_table_name")
    
    @classmethod
    def create_table_object(cls, metadata: MetaData, details_dict: Dict[str, Any]) -> Table:
        """Create a SQLAlchemy Table instance from this model"""
        
        table_name = cls.get_table_name(details_dict)
            
        columns = []
        
        # Process each field to create appropriate SQLAlchemy Column objects
        for field_name, field in cls.model_fields.items():
            # Get the field type
            field_type = field.annotation
            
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
                unique=sa_config.unique
            )
            
            columns.append(column)
            
        return Table(table_name, metadata, *columns)
    
    @classmethod
    def get_column_names(cls) -> List[str]:
        """Return a list of column names for this model"""
        return list(cls.model_fields.keys())