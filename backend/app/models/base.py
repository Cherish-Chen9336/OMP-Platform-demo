"""
Base Model Module

This module provides a base class for all database models with common fields.
Using a base class ensures consistency across all tables and reduces code duplication.

Why use a base model?
1. DRY Principle: Common fields defined once
2. Consistency: All tables have same primary key type, timestamp format
3. Auditability: created_at/updated_at/created_by/updated_by on every record
4. Soft Delete: Safe deletion with audit trail
5. Maintainability: Easy to add new common fields to all models
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import Column, Integer, DateTime, Boolean, ForeignKey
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


@declarative_mixin
class AuditMixin:
    """
    Mixin for audit tracking fields.
    
    Tracks which user created and last updated each record.
    Essential for:
    - Compliance and auditing
    - Troubleshooting data issues
    - Understanding user behavior
    """
    
    @declared_attr
    def created_by(cls) -> Column:
        """
        User ID who created this record.
        
        - nullable=True: Some records may be system-generated
        - ForeignKey: Links to users table
        - No cascade delete: Preserve audit trail even if user is deleted
        """
        return Column(
            Integer,
            ForeignKey('users.id', ondelete='SET NULL'),
            nullable=True,
            comment="ID of user who created this record"
        )
    
    @declared_attr
    def updated_by(cls) -> Column:
        """
        User ID who last updated this record.
        
        - nullable=True: May not have updates yet
        - Should be updated in service layer on each modification
        """
        return Column(
            Integer,
            ForeignKey('users.id', ondelete='SET NULL'),
            nullable=True,
            comment="ID of user who last updated this record"
        )


@declarative_mixin
class SoftDeleteMixin:
    """
    Mixin for soft delete functionality.
    
    Soft delete means records are marked as deleted rather than physically removed.
    
    Benefits:
    - Data recovery: Can undelete if mistake
    - Audit trail: History is preserved
    - Referential integrity: Foreign keys remain valid
    - Compliance: Some regulations require keeping deleted data
    
    Usage:
        # In repository/service layer:
        record.is_deleted = True
        record.deleted_at = datetime.utcnow()
        
        # In queries, always filter:
        query.filter(Model.is_deleted == False)
    """
    
    @declared_attr
    def is_deleted(cls) -> Column:
        """
        Soft delete flag.
        
        - default=False: New records are not deleted
        - index=True: Fast filtering of active records
        """
        return Column(
            Boolean,
            default=False,
            nullable=False,
            index=True,
            comment="Soft delete flag"
        )
    
    @declared_attr
    def deleted_at(cls) -> Column:
        """
        Timestamp when record was soft deleted.
        
        - nullable=True: Only set when deleted
        - Useful for audit reports and data retention policies
        """
        return Column(
            DateTime,
            nullable=True,
            comment="Timestamp when record was soft deleted"
        )


class BaseModel(TimestampMixin, AuditMixin, SoftDeleteMixin):
    """
    Base class for all database models.
    
    This is not a SQLAlchemy model itself (no __tablename__).
    Concrete models inherit from this class and add their specific fields.
    
    Common Fields:
    - id: Primary key (auto-incrementing integer)
    - created_at: When record was created
    - updated_at: When record was last modified
    - created_by: User who created the record
    - updated_by: User who last updated the record
    - is_deleted: Soft delete flag
    - deleted_at: When record was soft deleted
    
    Example usage:
        class Vendor(Base, BaseModel):
            __tablename__ = "vendors"
            
            name = Column(String(100), nullable=False)
            # id, created_at, updated_at, created_by, updated_by,
            # is_deleted, deleted_at are inherited
    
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
    
    def soft_delete(self, deleted_by: Optional[int] = None) -> None:
        """
        Mark this record as soft deleted.
        
        Args:
            deleted_by: User ID performing the deletion
            
        Example:
            vendor.soft_delete(deleted_by=current_user.id)
        """
        self.is_deleted = True
        self.deleted_at = datetime.utcnow()
        if deleted_by:
            self.updated_by = deleted_by
    
    def restore(self, restored_by: Optional[int] = None) -> None:
        """
        Restore a soft deleted record.
        
        Args:
            restored_by: User ID performing the restoration
            
        Example:
            vendor.restore(restored_by=current_user.id)
        """
        self.is_deleted = False
        self.deleted_at = None
        if restored_by:
            self.updated_by = restored_by
    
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
