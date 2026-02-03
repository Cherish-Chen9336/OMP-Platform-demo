"""
User Model Module

This module defines the User database model using SQLAlchemy ORM.
The User model represents users of the system with authentication and authorization.

SQLAlchemy ORM vs Raw SQL:
- ORM provides Python objects instead of SQL queries
- Type-safe: IDE can autocomplete and catch errors
- Database-agnostic: Same code works with PostgreSQL, MySQL, etc.
- Relationships: Easy to define and query related data
- Migrations: Alembic can auto-generate migrations from model changes
"""

from sqlalchemy import Column, String, Boolean, Enum as SQLEnum, Index
from sqlalchemy.orm import relationship
import enum

from app.core.database import Base
from app.models.base import BaseModel


class UserRole(str, enum.Enum):
    """
    User Role Enumeration
    
    Defines possible roles in the system.
    Using Enum ensures only valid roles can be assigned.
    
    Roles hierarchy (from least to most privileged):
    - USER: Regular user with basic access
    - MANAGER: Can manage teams and resources
    - ADMIN: Full administrative access
    - SUPERADMIN: System-level access (can manage admins)
    """
    USER = "user"
    MANAGER = "manager"
    ADMIN = "admin"
    SUPERADMIN = "superadmin"


class User(Base, BaseModel):
    """
    User Model
    
    Represents a user account in the system.
    
    Fields:
    - email: Unique email address (used for login)
    - username: Unique username (display name)
    - hashed_password: bcrypt hash of user's password
    - is_active: Whether account is active (soft delete flag)
    - is_superuser: Legacy superuser flag (consider using role instead)
    - role: User's role in the system
    
    Inherited from BaseModel:
    - id: Primary key
    - created_at: Account creation timestamp
    - updated_at: Last modification timestamp
    
    Security Notes:
    - NEVER store plain-text passwords, only hashed
    - Email and username must be unique (enforced by database)
    - Use indexes on frequently queried fields (email, username)
    """
    
    __tablename__ = "users"
    
    # Authentication fields
    email = Column(
        String(255),
        unique=True,
        nullable=False,
        index=True,  # Index for fast lookups during login
        comment="User's email address (unique)"
    )
    
    username = Column(
        String(50),
        unique=True,
        nullable=False,
        index=True,  # Index for fast username searches
        comment="User's username (unique)"
    )
    
    hashed_password = Column(
        String(255),
        nullable=False,
        comment="bcrypt hashed password"
    )
    
    # Status fields
    is_active = Column(
        Boolean,
        default=True,
        nullable=False,
        comment="Whether user account is active"
    )
    
    is_superuser = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="Legacy superuser flag (use role=SUPERADMIN instead)"
    )
    
    # Role-based access control
    role = Column(
        SQLEnum(UserRole),
        default=UserRole.USER,
        nullable=False,
        comment="User's role in the system"
    )
    
    # Additional user information
    full_name = Column(
        String(100),
        nullable=True,
        comment="User's full name"
    )
    
    # Composite indexes for common query patterns
    __table_args__ = (
        # Index for login queries: WHERE email = ? AND is_active = true
        Index('ix_users_email_active', 'email', 'is_active'),
        # Index for user listing: WHERE is_active = true ORDER BY created_at
        Index('ix_users_active_created', 'is_active', 'created_at'),
    )
    
    def __repr__(self) -> str:
        """String representation showing key user info."""
        return f"<User(id={self.id}, email='{self.email}', role={self.role.value})>"
    
    def has_role(self, required_role: UserRole) -> bool:
        """
        Check if user has required role or higher.
        
        Role hierarchy: USER < MANAGER < ADMIN < SUPERADMIN
        
        Args:
            required_role: Minimum required role
        
        Returns:
            True if user has required role or higher
        
        Example:
            if user.has_role(UserRole.ADMIN):
                # User is ADMIN or SUPERADMIN
        """
        role_hierarchy = {
            UserRole.USER: 0,
            UserRole.MANAGER: 1,
            UserRole.ADMIN: 2,
            UserRole.SUPERADMIN: 3,
        }
        return role_hierarchy[self.role] >= role_hierarchy[required_role]
