"""
Pytest Configuration and Fixtures

This file contains pytest fixtures that are shared across all tests.
Fixtures provide a way to set up and tear down test dependencies.

Common fixtures:
- db: Provides a test database session
- client: Provides a TestClient for API testing
- test_user: Creates a test user
"""

import pytest
from typing import Generator
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from app.main import app
from app.core.database import Base, get_db
from app.models.user import User
from app.core.security import get_password_hash


# Use an in-memory SQLite database for testing
# This is fast and isolated from production database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}  # Needed for SQLite
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db() -> Generator[Session, None, None]:
    """
    Create a fresh database for each test.
    
    This fixture:
    1. Creates all tables
    2. Provides a database session
    3. Rolls back all changes after test
    4. Drops all tables
    
    Scope: function - Each test gets a clean database
    
    Usage:
        def test_create_user(db):
            user = User(email="test@example.com")
            db.add(user)
            db.commit()
            assert user.id is not None
    """
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    # Create a session
    db = TestingSessionLocal()
    
    try:
        yield db
    finally:
        # Rollback and close session
        db.rollback()
        db.close()
        
        # Drop all tables
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db: Session) -> Generator[TestClient, None, None]:
    """
    Create a FastAPI TestClient with test database.
    
    This fixture:
    1. Overrides the get_db dependency to use test database
    2. Provides a TestClient for making requests
    
    Usage:
        def test_health_check(client):
            response = client.get("/health")
            assert response.status_code == 200
    """
    # Override the get_db dependency
    def override_get_db():
        try:
            yield db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    # Create test client
    with TestClient(app) as test_client:
        yield test_client
    
    # Clear overrides
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
def test_user(db: Session) -> User:
    """
    Create a test user.
    
    This fixture creates a user that can be used in tests
    that require authentication.
    
    Usage:
        def test_get_user_profile(client, test_user):
            # Login and get token
            response = client.post("/api/v1/auth/login", ...)
            # Use token to access protected endpoint
    """
    user = User(
        email="test@example.com",
        username="testuser",
        full_name="Test User",
        hashed_password=get_password_hash("testpass123"),
        is_active=True,
        is_superuser=False,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture(scope="function")
def test_admin(db: Session) -> User:
    """
    Create a test admin user.
    
    Usage:
        def test_admin_endpoint(client, test_admin):
            # Test admin-only endpoints
    """
    from app.models.user import UserRole
    
    admin = User(
        email="admin@example.com",
        username="adminuser",
        full_name="Admin User",
        hashed_password=get_password_hash("adminpass123"),
        is_active=True,
        is_superuser=True,
        role=UserRole.ADMIN,
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    return admin


@pytest.fixture(scope="function")
def auth_headers(client: TestClient, test_user: User) -> dict:
    """
    Get authentication headers for test user.
    
    This fixture logs in the test user and returns headers
    with the JWT token.
    
    Usage:
        def test_protected_endpoint(client, auth_headers):
            response = client.get("/api/v1/users/me", headers=auth_headers)
            assert response.status_code == 200
    """
    response = client.post(
        "/api/v1/auth/login",
        data={
            "username": test_user.email,
            "password": "testpass123",
        },
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(scope="function")
def admin_headers(client: TestClient, test_admin: User) -> dict:
    """
    Get authentication headers for admin user.
    
    Usage:
        def test_admin_endpoint(client, admin_headers):
            response = client.delete("/api/v1/users/1", headers=admin_headers)
            assert response.status_code == 200
    """
    response = client.post(
        "/api/v1/auth/login",
        data={
            "username": test_admin.email,
            "password": "adminpass123",
        },
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
