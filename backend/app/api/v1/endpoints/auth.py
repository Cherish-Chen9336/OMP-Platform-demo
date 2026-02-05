"""
Authentication Endpoints Module

This module provides authentication-related API endpoints:
- User registration
- User login (JWT token generation)
- Current user profile
- Password management

RESTful API Design:
- POST /register: Create new user account
- POST /login: Authenticate and get token
- GET /me: Get current user profile
- POST /change-password: Change user password
"""

from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import create_access_token
from app.services.user_service import UserService
from app.schemas.user import UserCreate, UserResponse, Token, UserLogin
from app.api.deps import get_current_user, CurrentUser
from app.models.user import User


# Create router
# prefix and tags are for API documentation and organization
router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(
    user_create: UserCreate,
    db: Annotated[Session, Depends(get_db)]
) -> UserResponse:
    """
    Register a new user.
    
    **Request Body:**
    - email: Valid email address (unique)
    - username: Username 3-50 characters (unique)
    - password: Password min 8 characters
    - full_name: Optional full name
    - role: User role (default: user)
    
    **Returns:**
    - 201: User created successfully
    - 400: Email or username already exists
    
    **Business Logic:**
    1. Validate input data (handled by Pydantic schema)
    2. Check if email/username already exists
    3. Hash password
    4. Create user in database
    5. Return user data (without password)
    
    **Security:**
    - Password is hashed before storage
    - Password is never returned in response
    - Email validation ensures proper format
    """
    user_service = UserService(db)
    return user_service.create_user(user_create)


@router.post("/login", response_model=Token)
def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Annotated[Session, Depends(get_db)]
) -> Token:
    """
    Login with email and password to get JWT token.
    
    **OAuth2 Password Flow:**
    This endpoint follows OAuth2 password flow specification.
    Clients should send credentials as form data (not JSON).
    
    **Request Body (form data):**
    - username: User's email (OAuth2 spec uses 'username' field)
    - password: User's password
    
    **Returns:**
    - 200: Login successful, returns JWT token
    - 401: Invalid credentials
    
    **Business Logic:**
    1. Authenticate user with email and password
    2. Generate JWT token with user ID
    3. Return token to client
    
    **Token Usage:**
    Client should include token in subsequent requests:
    ```
    Authorization: Bearer <access_token>
    ```
    
    **Security:**
    - Password is verified against hashed version
    - Failed login doesn't reveal if email exists
    - Token expires after configured time
    - Token is signed and can't be forged
    
    **Example:**
    ```bash
    curl -X POST "http://localhost:8000/api/v1/auth/login" \\
      -H "Content-Type: application/x-www-form-urlencoded" \\
      -d "username=user@example.com&password=SecurePass123!"
    ```
    """
    user_service = UserService(db)
    
    # Authenticate user
    # OAuth2PasswordRequestForm uses 'username' field, but we accept email
    user = user_service.authenticate_user(form_data.username, form_data.password)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token
    # Token contains user ID in 'sub' (subject) claim
    access_token = create_access_token(data={"sub": str(user.id)})
    
    return Token(access_token=access_token, token_type="bearer")


@router.post("/login-json", response_model=Token)
def login_json(
    user_login: UserLogin,
    db: Annotated[Session, Depends(get_db)]
) -> Token:
    """
    Login with JSON body (alternative to form data).
    
    This endpoint is more convenient for modern web/mobile apps
    that prefer JSON over form data.
    
    **Request Body (JSON):**
    ```json
    {
      "email": "user@example.com",
      "password": "SecurePass123!"
    }
    ```
    
    **Returns:**
    - 200: Login successful, returns JWT token
    - 401: Invalid credentials
    
    **Example:**
    ```bash
    curl -X POST "http://localhost:8000/api/v1/auth/login-json" \\
      -H "Content-Type: application/json" \\
      -d '{"email":"user@example.com","password":"SecurePass123!"}'
    ```
    """
    user_service = UserService(db)
    
    # Authenticate user
    user = user_service.authenticate_user(user_login.email, user_login.password)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token
    access_token = create_access_token(data={"sub": str(user.id)})
    
    return Token(access_token=access_token, token_type="bearer")


@router.get("/me", response_model=UserResponse)
def get_current_user_profile(
    current_user: CurrentUser
) -> UserResponse:
    """
    Get current authenticated user's profile.
    
    **Authentication Required:**
    Must include valid JWT token in Authorization header:
    ```
    Authorization: Bearer <access_token>
    ```
    
    **Returns:**
    - 200: User profile data
    - 401: Invalid or missing token
    - 403: User account is inactive
    
    **Use Cases:**
    - Display user profile in UI
    - Verify authentication status
    - Get user permissions/role
    
    **Example:**
    ```bash
    curl -X GET "http://localhost:8000/api/v1/auth/me" \\
      -H "Authorization: Bearer <your_token>"
    ```
    
    **Dependency Injection:**
    The `current_user` parameter is automatically populated by FastAPI
    using the `get_current_user` dependency. This dependency:
    1. Extracts token from Authorization header
    2. Validates token signature and expiration
    3. Fetches user from database
    4. Checks if user is active
    """
    return UserResponse.model_validate(current_user)


@router.get("/codes", response_model=list[str])
def get_access_codes(
    current_user: CurrentUser
) -> list[str]:
    """
    Get user access codes/permissions.
    
    **Authentication Required:**
    Must include valid JWT token in Authorization header.
    
    **Returns:**
    List of permission codes the user has access to
    
    **Note:**
    This is a placeholder implementation. In a real system,
    this would return actual permission codes based on user roles.
    
    **Example:**
    ```bash
    curl -X GET "http://localhost:8000/api/v1/auth/codes" \\
      -H "Authorization: Bearer <access_token>"
    ```
    """
    # TODO: Implement proper permission system
    # For now, return basic permissions based on role
    base_codes = ["AC_100000"]  # Basic access
    
    if current_user.role.value in ["admin", "superadmin"]:
        base_codes.extend(["AC_100100", "AC_100110", "AC_100120"])  # Admin permissions
    
    return base_codes


@router.post("/test-token", response_model=UserResponse)
def test_token(current_user: CurrentUser) -> UserResponse:
    """
    Test if authentication token is valid.
    
    This endpoint can be used by clients to:
    - Validate token before making important requests
    - Check if token has expired
    - Refresh UI with current user data
    
    **Returns:**
    - 200: Token is valid, returns user data
    - 401: Token is invalid or expired
    """
    return UserResponse.model_validate(current_user)
