"""
Base Model Module

This module provides a base class for all database models with common fields.
Using a base class ensures consistency across all tables and reduces code duplication.

Why use a base model?
1. DRY Principle: Common fields defined once
2. Consistency: All tables have same primary key type, timestamp format
3. Auditability: created_at/updated_at on every record
4. Maintainability: Easy to add new common fields to all models
"""

from datetime import datetime
from sqlalchemy import Column, Integer, DateTime
from sqlalchemy.orm import declarative_mixin, declared_attr


@declarative_mixin
class TimestampMixin:
    """
    Mixin for timestamp fields.
    
    Mixins allow us to add fields to multiple models without inheritance.
    This pattern is useful when you want to compose model behavior.
    """
    
    @declared_attr
    def created_at(cls) -> Column:
        """
        Record creation timestamp.
        
        - default: Set when record is first inserted
        - nullable=False: This field is required
        - Using UTC ensures consistency across time zones
        """
        return Column(
            DateTime,
            default=datetime.utcnow,
            nullable=False,
            comment="Timestamp when record was created"
        )
    
    @declared_attr
    def updated_at(cls) -> Column:
        """
        Record last update timestamp.
        
        - default: Set when record is first inserted
        - onupdate: Automatically updated on every UPDATE
        - This allows tracking when data was last modified
        """
        return Column(
            DateTime,
            default=datetime.utcnow,
            onupdate=datetime.utcnow,
            nullable=False,
            comment="Timestamp when record was last updated"
        )


class BaseModel(TimestampMixin):
    """
    Base class for all database models.
    
    This is not a SQLAlchemy model itself (no __tablename__).
    Concrete models inherit from this class and add their specific fields.
    
    Common Fields:
    - id: Primary key (auto-incrementing integer)
    - created_at: When record was created
    - updated_at: When record was last modified
    
    Example usage:
        class User(Base, BaseModel):
            __tablename__ = "users"
            
            email = Column(String, unique=True, nullable=False)
            # id, created_at, updated_at are inherited
    
    Why Integer primary keys?
    - Efficient for indexing and joins
    - Sequential IDs are predictable (use UUIDs if this is a concern)
    - Smaller storage footprint than UUIDs
    """
    
    @declared_attr
    def id(cls) -> Column:
        """
        Primary key field.
        
        - autoincrement: Database generates sequential IDs
        - primary_key: This field uniquely identifies records
        - Integer: Efficient and widely supported
        """
        return Column(
            Integer,
            primary_key=True,
            autoincrement=True,
            comment="Primary key"
        )
    
    def dict(self) -> dict:
        """
        Convert model instance to dictionary.
        
        Useful for:
        - Serialization
        - API responses
        - Logging
        
        Returns:
            Dictionary of all column values
        """
        return {
            column.name: getattr(self, column.name)
            for column in self.__table__.columns
        }
    
    def __repr__(self) -> str:
        """
        String representation of model instance.
        
        Useful for debugging and logging.
        Shows class name and primary key.
        """
        return f"<{self.__class__.__name__}(id={self.id})>"
