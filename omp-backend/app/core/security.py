"""
Security Utilities Module

This module provides authentication and security utilities:
- Password hashing and verification
- JWT token creation and validation
- Security-related helper functions

Security Best Practices:
1. Never store plain-text passwords - always hash them
2. Use strong, salted hashing algorithms (bcrypt)
3. JWT tokens should expire after reasonable time periods
4. Secret keys should be random and kept secure
5. Use HTTPS in production to prevent token interception
"""

from datetime import datetime, timedelta
from typing import Any
from jose import jwt, JWTError
from passlib.context import CryptContext

from app.core.config import settings


# Password hashing context
# bcrypt is the recommended algorithm for password hashing
# - It's slow by design (prevents brute force attacks)
# - Automatically handles salt generation
# - Widely tested and secure
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def create_access_token(data: dict[str, Any], expires_delta: timedelta | None = None) -> str:
    """
    Create a JWT access token.
    
    JWT (JSON Web Token) is a compact, URL-safe token format that contains
    claims about the user. It's signed with our secret key so we can verify
    it hasn't been tampered with.
    
    Token Structure:
    - Header: Algorithm and token type
    - Payload: User data (claims) like user_id, email, expiration
    - Signature: Ensures token hasn't been modified
    
    Args:
        data: Dictionary of claims to encode in the token (e.g., {"sub": user_id})
        expires_delta: Optional custom expiration time
    
    Returns:
        Encoded JWT token string
    
    Security Notes:
    - Token contains user data but is not encrypted (don't put sensitive data)
    - Token is signed so we can verify authenticity
    - Expiration prevents old tokens from being used indefinitely
    - If SECRET_KEY is compromised, attacker can forge tokens
    """
    to_encode = data.copy()
    
    # Set expiration time
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    
    # Add standard JWT claims
    to_encode.update({
        "exp": expire,  # Expiration time
        "iat": datetime.utcnow(),  # Issued at time
    })
    
    # Encode and sign the token
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    return encoded_jwt


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against its hash.
    
    This is used during login to check if the provided password matches
    the stored hash.
    
    Args:
        plain_password: The password provided by the user
        hashed_password: The hashed password stored in database
    
    Returns:
        True if password matches, False otherwise
    
    How it works:
    - bcrypt extracts the salt from the hashed password
    - Hashes the plain password with the same salt
    - Compares the result with the stored hash
    - This is timing-attack resistant
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """
    Hash a password for storage.
    
    This should be called before storing a user's password in the database.
    NEVER store plain-text passwords!
    
    Args:
        password: The plain-text password to hash
    
    Returns:
        Hashed password string safe for database storage
    
    How bcrypt works:
    1. Generates a random salt
    2. Combines password + salt
    3. Applies bcrypt hashing algorithm multiple rounds
    4. Returns salt + hash (so salt is available for verification)
    
    Example hashed password:
    $2b$12$KIXqJzPcKx5fJ5J5J5J5JeJ5J5J5J5J5J5J5J5J5J5J5J5J5J5J5
    ^^^^ = bcrypt algorithm version
         ^^ = cost factor (number of rounds, 12 = 2^12 iterations)
              ^^^^^^^^^^^^ = salt
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ = hash
    """
    return pwd_context.hash(password)


def decode_token(token: str) -> dict[str, Any] | None:
    """
    Decode and verify a JWT token.
    
    This extracts the payload from a JWT token and verifies:
    1. Signature is valid (token wasn't tampered with)
    2. Token hasn't expired
    3. Token format is correct
    
    Args:
        token: The JWT token string
    
    Returns:
        Dictionary of token claims if valid, None if invalid
    
    Usage:
        token_data = decode_token(token)
        if token_data:
            user_id = token_data.get("sub")
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        return payload
    except JWTError:
        # Token is invalid, expired, or malformed
        return None
