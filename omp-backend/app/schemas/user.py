"""
User Schemas Module

Pydantic schemas for request/response validation and serialization.

Pydantic vs SQLAlchemy Models:
- SQLAlchemy models: Database representation (ORM)
- Pydantic schemas: API representation (validation & serialization)

Why separate schemas and models?
1. Separation of concerns: DB layer vs API layer
2. Security: Don't expose hashed_password in responses
3. Flexibility: API schema can differ from DB schema
4. Validation: Pydantic validates input data automatically

Schema Types:
- Base: Shared fields between schemas
- Create: Fields required when creating a resource
- Update: Fields that can be updated (all optional)
- InDB: Fields as stored in database
- Response: Fields returned to client
"""

from datetime import datetime
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional

from app.models.user import UserRole


# Base Schema (shared fields)
class UserBase(BaseModel):
    """
    Base user schema with common fields.
    
    Other schemas inherit from this to avoid duplication.
    Contains fields that appear in multiple contexts.
    """
    email: EmailStr = Field(
        ...,
        description="User's email address",
        examples=["user@example.com"]
    )
    username: str = Field(
        ...,
        min_length=3,
        max_length=50,
        description="Unique username",
        examples=["john_doe"]
    )
    full_name: Optional[str] = Field(
        None,
        max_length=100,
        description="User's full name",
        examples=["John Doe"]
    )


# Create Schema (for registration)
class UserCreate(UserBase):
    """
    Schema for creating a new user.
    
    Used in registration endpoint.
    Includes password which is hashed before storage.
    
    Validation:
    - Email must be valid format (handled by EmailStr)
    - Password must meet minimum security requirements
    - Username must be 3-50 characters
    """
    password: str = Field(
        ...,
        min_length=8,
        max_length=100,
        description="User's password (min 8 characters)",
        examples=["SecurePass123!"]
    )
    role: UserRole = Field(
        default=UserRole.USER,
        description="User's role in the system"
    )
    
    # Example for API documentation
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "email": "user@example.com",
                "username": "john_doe",
                "full_name": "John Doe",
                "password": "SecurePass123!",
                "role": "user"
            }
        }
    )


# Update Schema (for profile updates)
class UserUpdate(BaseModel):
    """
    Schema for updating user information.
    
    All fields are optional - only provided fields will be updated.
    This follows PATCH semantics (partial update).
    
    Note: We don't allow updating email/username here to prevent
    conflicts. Use separate endpoints for those operations.
    """
    full_name: Optional[str] = Field(
        None,
        max_length=100,
        description="User's full name"
    )
    password: Optional[str] = Field(
        None,
        min_length=8,
        max_length=100,
        description="New password (will be hashed)"
    )
    is_active: Optional[bool] = Field(
        None,
        description="Whether user account is active"
    )
    role: Optional[UserRole] = Field(
        None,
        description="User's role in the system"
    )


# Response Schema (returned to client)
class UserResponse(UserBase):
    """
    Schema for user in API responses.
    
    Security: Does NOT include hashed_password.
    Includes all safe-to-expose fields.
    
    This is what clients receive when they request user data.
    """
    id: int = Field(..., description="User's unique ID")
    is_active: bool = Field(..., description="Whether account is active")
    is_superuser: bool = Field(..., description="Whether user is superuser")
    role: UserRole = Field(..., description="User's role")
    created_at: datetime = Field(..., description="Account creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    
    # Pydantic v2 configuration
    model_config = ConfigDict(
        from_attributes=True,  # Allow creating from ORM models
        json_schema_extra={
            "example": {
                "id": 1,
                "email": "user@example.com",
                "username": "john_doe",
                "full_name": "John Doe",
                "is_active": True,
                "is_superuser": False,
                "role": "user",
                "created_at": "2024-01-15T10:30:00",
                "updated_at": "2024-01-15T10:30:00"
            }
        }
    )


# Database Schema (internal use)
class UserInDB(UserResponse):
    """
    Schema representing user as stored in database.
    
    Includes hashed_password for internal use only.
    NEVER return this schema directly to clients!
    
    Usage: Internal operations, authentication
    """
    hashed_password: str = Field(..., description="bcrypt hashed password")


# Login Schema
class UserLogin(BaseModel):
    """
    Schema for login requests.
    
    Accepts either email or username along with password.
    """
    email: EmailStr = Field(
        ...,
        description="User's email address",
        examples=["user@example.com"]
    )
    password: str = Field(
        ...,
        description="User's password",
        examples=["SecurePass123!"]
    )
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "email": "user@example.com",
                "password": "SecurePass123!"
            }
        }
    )


# Token Schemas
class Token(BaseModel):
    """
    Schema for JWT token response.
    
    Returned after successful login.
    """
    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer"
            }
        }
    )


class TokenData(BaseModel):
    """
    Schema for token payload data.
    
    This represents the decoded JWT token contents.
    Used internally for authentication.
    """
    user_id: Optional[int] = None
    email: Optional[str] = None
