"""
API Dependencies Module

This module provides dependency injection functions for FastAPI endpoints.
Dependencies are reusable components that can be injected into route handlers.

What is Dependency Injection?
- Pattern where objects receive their dependencies from external sources
- FastAPI's Depends() handles the injection automatically
- Makes code more modular, testable, and maintainable

Common Dependencies:
- get_db: Provides database session
- get_current_user: Provides authenticated user
- require_admin: Ensures user has admin role
"""

from typing import Annotated
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_token
from app.models.user import User, UserRole
from app.repositories.user_repository import UserRepository


# OAuth2 scheme for token authentication
# tokenUrl is the endpoint where clients get tokens (our /login endpoint)
# This tells FastAPI where to look for the token (Authorization: Bearer <token>)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[Session, Depends(get_db)]
) -> User:
    """
    Get currently authenticated user from JWT token.
    
    This dependency:
    1. Extracts token from Authorization header
    2. Decodes and verifies the token
    3. Fetches user from database
    4. Validates user is active
    
    Args:
        token: JWT token from Authorization header (injected by oauth2_scheme)
        db: Database session (injected by get_db)
    
    Returns:
        User model of authenticated user
    
    Raises:
        HTTPException 401: If token is invalid or user not found/inactive
    
    Usage in endpoints:
        @router.get("/me")
        def get_me(current_user: User = Depends(get_current_user)):
            return current_user
    
    Why this pattern?
    - Automatic token extraction and validation
    - Code reuse across all protected endpoints
    - Easy to test (mock the dependency)
    - Clear declaration of endpoint requirements
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    # Decode token
    token_data = decode_token(token)
    if token_data is None:
        raise credentials_exception
    
    # Extract user_id from token
    user_id: int | None = token_data.get("sub")
    if user_id is None:
        raise credentials_exception
    
    # Fetch user from database
    user_repo = UserRepository(db)
    user = user_repo.get_by_id(int(user_id))
    
    if user is None:
        raise credentials_exception
    
    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )
    
    return user


async def get_current_active_user(
    current_user: Annotated[User, Depends(get_current_user)]
) -> User:
    """
    Get current active user.
    
    Additional layer on top of get_current_user for explicit active check.
    Useful for endpoints that specifically require active users.
    
    Args:
        current_user: User from get_current_user dependency
    
    Returns:
        Active user
    
    Raises:
        HTTPException 403: If user is inactive
    
    Note: This is somewhat redundant with get_current_user's check,
    but kept for clarity and potential future logic.
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user"
        )
    return current_user


async def require_role(required_role: UserRole):
    """
    Dependency factory for role-based access control.
    
    Creates a dependency that checks if user has required role.
    
    Args:
        required_role: Minimum required role
    
    Returns:
        Dependency function that validates user role
    
    Usage:
        # Require admin role
        @router.delete("/users/{user_id}")
        def delete_user(
            user_id: int,
            current_user: User = Depends(require_role(UserRole.ADMIN))
        ):
            # Only admins can access this endpoint
    
    Why this pattern?
    - Declarative: Role requirement is clear in function signature
    - Reusable: Same dependency can be used across endpoints
    - Composable: Can combine with other dependencies
    """
    async def role_checker(
        current_user: Annotated[User, Depends(get_current_user)]
    ) -> User:
        if not current_user.has_role(required_role):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required role: {required_role.value}"
            )
        return current_user
    
    return role_checker


# Type aliases for cleaner endpoint signatures
# These make endpoint signatures more readable and consistent
CurrentUser = Annotated[User, Depends(get_current_user)]
ActiveUser = Annotated[User, Depends(get_current_active_user)]
AdminUser = Annotated[User, Depends(require_role(UserRole.ADMIN))]
SuperUser = Annotated[User, Depends(require_role(UserRole.SUPERADMIN))]


# Example usage in endpoints:
# def get_profile(current_user: CurrentUser):
#     # current_user is automatically injected and validated
#     return current_user
#
# def admin_only(admin_user: AdminUser):
#     # Only admins can access this
#     return {"message": "Admin access granted"}
