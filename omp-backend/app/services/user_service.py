"""
User Service Module

The Service Layer contains business logic and orchestrates repositories.
It sits between API endpoints and data access layer.

Layered Architecture:
┌─────────────────────┐
│   API Endpoints     │  ← Handle HTTP requests/responses
├─────────────────────┤
│   Service Layer     │  ← Business logic (THIS MODULE)
├─────────────────────┤
│  Repository Layer   │  ← Data access
├─────────────────────┤
│     Database        │
└─────────────────────┘

Why use Service Layer?
1. Business Logic Centralization: All business rules in one place
2. Reusability: Services can be used by multiple endpoints
3. Transaction Management: Services coordinate multiple repositories
4. Testability: Easy to test business logic without HTTP layer
5. Validation: Additional validation beyond schema validation

Service vs Repository:
- Repository: "Get user by email"
- Service: "Register new user" (check if email exists, validate, create user, send welcome email)
"""

from typing import Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate, UserUpdate, UserResponse
from app.models.user import User
from app.core.security import verify_password


class UserService:
    """
    User Service
    
    Handles user-related business operations.
    Coordinates between repositories and applies business rules.
    """
    
    def __init__(self, db: Session):
        """
        Initialize service with database session.
        
        Args:
            db: SQLAlchemy database session
        """
        self.db = db
        self.user_repo = UserRepository(db)
    
    def get_user_by_id(self, user_id: int) -> UserResponse:
        """
        Get user by ID.
        
        Args:
            user_id: User's ID
        
        Returns:
            User response schema
        
        Raises:
            HTTPException: If user not found (404)
        
        Business Rule: Only return active users
        """
        user = self.user_repo.get_by_id(user_id)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User with id {user_id} not found"
            )
        
        return UserResponse.model_validate(user)
    
    def get_user_by_email(self, email: str) -> Optional[User]:
        """
        Get user by email (internal use).
        
        Args:
            email: User's email
        
        Returns:
            User model or None
        
        Note: Returns User model (not schema) for internal use
        """
        return self.user_repo.get_by_email(email)
    
    def get_all_users(
        self,
        skip: int = 0,
        limit: int = 100,
        include_inactive: bool = False
    ) -> list[UserResponse]:
        """
        Get all users with pagination.
        
        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return
            include_inactive: Whether to include inactive users
        
        Returns:
            List of user response schemas
        
        Business Rule: Default limit of 100 to prevent large responses
        """
        # Enforce maximum limit
        if limit > 100:
            limit = 100
        
        users = self.user_repo.get_all(skip, limit, include_inactive)
        return [UserResponse.model_validate(user) for user in users]
    
    def create_user(self, user_create: UserCreate) -> UserResponse:
        """
        Create a new user.
        
        Args:
            user_create: User creation schema
        
        Returns:
            Created user response schema
        
        Raises:
            HTTPException: If email or username already exists (400)
        
        Business Rules:
        1. Email must be unique
        2. Username must be unique
        3. Password must be hashed (handled by repository)
        4. Initial users are active by default
        """
        # Check if email already exists
        if self.user_repo.exists_by_email(user_create.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Check if username already exists
        if self.user_repo.exists_by_username(user_create.username):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken"
            )
        
        # Create user
        user = self.user_repo.create(user_create)
        
        # TODO: Send welcome email
        # TODO: Log user creation event
        
        return UserResponse.model_validate(user)
    
    def update_user(self, user_id: int, user_update: UserUpdate) -> UserResponse:
        """
        Update an existing user.
        
        Args:
            user_id: User's ID
            user_update: User update schema
        
        Returns:
            Updated user response schema
        
        Raises:
            HTTPException: If user not found (404)
        
        Business Rules:
        1. Only existing users can be updated
        2. Password is hashed if changed
        3. updated_at timestamp is automatically updated
        """
        user = self.user_repo.get_by_id(user_id)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User with id {user_id} not found"
            )
        
        updated_user = self.user_repo.update(user, user_update)
        
        # TODO: Log user update event
        # TODO: Send notification if important fields changed
        
        return UserResponse.model_validate(updated_user)
    
    def delete_user(self, user_id: int) -> dict:
        """
        Soft delete a user.
        
        Args:
            user_id: User's ID
        
        Returns:
            Success message
        
        Raises:
            HTTPException: If user not found (404)
        
        Business Rule: Use soft delete (deactivate) instead of hard delete
        This preserves data for audit purposes.
        """
        user = self.user_repo.get_by_id(user_id)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User with id {user_id} not found"
            )
        
        self.user_repo.soft_delete(user)
        
        # TODO: Log user deletion event
        # TODO: Revoke all user sessions/tokens
        
        return {"message": f"User {user_id} deactivated successfully"}
    
    def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """
        Authenticate user with email and password.
        
        Args:
            email: User's email
            password: Plain text password
        
        Returns:
            User model if authentication successful, None otherwise
        
        Business Rules:
        1. User must exist
        2. User must be active
        3. Password must match hashed password
        
        Security: This method doesn't raise exceptions to avoid
        revealing whether email exists (prevents user enumeration).
        """
        user = self.user_repo.get_by_email(email)
        
        # User doesn't exist
        if not user:
            return None
        
        # User is inactive
        if not user.is_active:
            return None
        
        # Password doesn't match
        if not verify_password(password, user.hashed_password):
            return None
        
        return user
    
    def change_password(
        self,
        user_id: int,
        current_password: str,
        new_password: str
    ) -> UserResponse:
        """
        Change user's password.
        
        Args:
            user_id: User's ID
            current_password: Current password for verification
            new_password: New password to set
        
        Returns:
            Updated user response schema
        
        Raises:
            HTTPException: If user not found (404) or current password wrong (400)
        
        Business Rules:
        1. Must verify current password before changing
        2. New password must meet security requirements (handled by schema)
        3. Password must be hashed before storage
        """
        user = self.user_repo.get_by_id(user_id)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User with id {user_id} not found"
            )
        
        # Verify current password
        if not verify_password(current_password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is incorrect"
            )
        
        # Update password
        user_update = UserUpdate(password=new_password)
        updated_user = self.user_repo.update(user, user_update)
        
        # TODO: Log password change event
        # TODO: Send email notification
        # TODO: Revoke all existing sessions (force re-login)
        
        return UserResponse.model_validate(updated_user)
