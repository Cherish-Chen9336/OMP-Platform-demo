"""
User Management Endpoints Module

This module provides CRUD endpoints for user management.
These are administrative endpoints for managing user accounts.

RESTful API Design:
- GET /users: List all users (with pagination)
- GET /users/{user_id}: Get specific user
- PUT /users/{user_id}: Update user
- DELETE /users/{user_id}: Delete (deactivate) user

Access Control:
- Most endpoints require admin role
- Users can view their own profile without admin role
"""

from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.user_service import UserService
from app.schemas.user import UserResponse, UserUpdate
from app.api.deps import get_current_user, AdminUser, CurrentUser
from app.models.user import User, UserRole


# Create router for user endpoints
router = APIRouter()


@router.get("/", response_model=list[UserResponse])
def get_users(
    skip: Annotated[int, Query(ge=0, description="Number of records to skip")] = 0,
    limit: Annotated[int, Query(ge=1, le=100, description="Maximum records to return")] = 10,
    include_inactive: Annotated[bool, Query(description="Include inactive users")] = False,
    db: Annotated[Session, Depends(get_db)] = None,
    current_user: AdminUser = None
) -> list[UserResponse]:
    """
    Get list of users with pagination.
    
    **Authentication Required:** Admin role
    
    **Query Parameters:**
    - skip: Number of records to skip (for pagination)
    - limit: Maximum number of records to return (1-100)
    - include_inactive: Whether to include inactive users
    
    **Returns:**
    - 200: List of users
    - 401: Not authenticated
    - 403: Insufficient permissions (not admin)
    
    **Pagination Example:**
    ```
    # First page (10 users)
    GET /api/v1/users?skip=0&limit=10
    
    # Second page (next 10 users)
    GET /api/v1/users?skip=10&limit=10
    
    # Third page
    GET /api/v1/users?skip=20&limit=10
    ```
    
    **Business Logic:**
    - Default: Only show active users
    - Admins can see inactive users with include_inactive=true
    - Results ordered by creation date (newest first)
    - Maximum limit enforced at service layer
    """
    user_service = UserService(db)
    return user_service.get_all_users(skip, limit, include_inactive)


@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUser
) -> UserResponse:
    """
    Get specific user by ID.
    
    **Authentication Required:** Yes
    
    **Access Control:**
    - Users can view their own profile
    - Admins can view any user profile
    
    **Path Parameters:**
    - user_id: User's ID
    
    **Returns:**
    - 200: User data
    - 401: Not authenticated
    - 403: Insufficient permissions
    - 404: User not found
    
    **Example:**
    ```bash
    curl -X GET "http://localhost:8000/api/v1/users/1" \\
      -H "Authorization: Bearer <token>"
    ```
    """
    # Check permissions: user can view own profile, or must be admin
    if current_user.id != user_id and not current_user.has_role(UserRole.ADMIN):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to view this user"
        )
    
    user_service = UserService(db)
    return user_service.get_user_by_id(user_id)


@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    user_update: UserUpdate,
    db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUser
) -> UserResponse:
    """
    Update user information.
    
    **Authentication Required:** Yes
    
    **Access Control:**
    - Users can update their own profile (limited fields)
    - Admins can update any user (all fields)
    
    **Path Parameters:**
    - user_id: User's ID
    
    **Request Body (all optional):**
    ```json
    {
      "full_name": "New Name",
      "password": "NewPassword123!",
      "is_active": true,
      "role": "admin"
    }
    ```
    
    **Returns:**
    - 200: User updated successfully
    - 401: Not authenticated
    - 403: Insufficient permissions
    - 404: User not found
    
    **Business Rules:**
    - Only provided fields are updated (PATCH semantics)
    - Password is hashed if changed
    - Regular users can't change role or is_active
    - updated_at timestamp is automatically updated
    
    **Example:**
    ```bash
    curl -X PUT "http://localhost:8000/api/v1/users/1" \\
      -H "Authorization: Bearer <token>" \\
      -H "Content-Type: application/json" \\
      -d '{"full_name":"John Smith"}'
    ```
    """
    # Check permissions
    is_self = current_user.id == user_id
    is_admin = current_user.has_role(UserRole.ADMIN)
    
    if not is_self and not is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to update this user"
        )
    
    # Regular users can't change role or active status
    if is_self and not is_admin:
        if user_update.role is not None or user_update.is_active is not None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot modify role or active status"
            )
    
    user_service = UserService(db)
    return user_service.update_user(user_id, user_update)


@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    db: Annotated[Session, Depends(get_db)],
    admin_user: AdminUser
) -> dict:
    """
    Delete (deactivate) user.
    
    **Authentication Required:** Admin role
    
    **Path Parameters:**
    - user_id: User's ID to delete
    
    **Returns:**
    - 200: User deactivated successfully
    - 401: Not authenticated
    - 403: Insufficient permissions (not admin)
    - 404: User not found
    
    **Business Logic:**
    - Uses soft delete (sets is_active=False)
    - Data is retained for audit purposes
    - User can't login after deactivation
    - Admin can reactivate user by updating is_active
    
    **Security:**
    - Admins can't delete themselves (prevent lockout)
    - Super admin deletion requires special handling
    
    **Example:**
    ```bash
    curl -X DELETE "http://localhost:8000/api/v1/users/1" \\
      -H "Authorization: Bearer <admin_token>"
    ```
    """
    # Prevent admin from deleting themselves
    if admin_user.id == user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own account"
        )
    
    user_service = UserService(db)
    return user_service.delete_user(user_id)


@router.post("/change-password")
def change_password(
    current_password: str,
    new_password: str,
    db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUser
) -> UserResponse:
    """
    Change current user's password.
    
    **Authentication Required:** Yes
    
    **Request Body:**
    ```json
    {
      "current_password": "OldPassword123!",
      "new_password": "NewPassword123!"
    }
    ```
    
    **Returns:**
    - 200: Password changed successfully
    - 400: Current password is incorrect
    - 401: Not authenticated
    
    **Business Rules:**
    - Must provide correct current password
    - New password must meet security requirements (min 8 chars)
    - Password is hashed before storage
    - All existing sessions remain valid (consider invalidating them)
    
    **Security:**
    - Always require current password (prevents unauthorized changes)
    - Password strength enforced by schema validation
    - Consider: Send email notification on password change
    - Consider: Force logout on all devices after password change
    """
    user_service = UserService(db)
    return user_service.change_password(
        user_id=current_user.id,
        current_password=current_password,
        new_password=new_password
    )
