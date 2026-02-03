"""
Database Connection and Session Management

This module sets up SQLAlchemy engine, session factory, and base model.
It provides a dependency injection function for FastAPI routes to get database sessions.

Architecture Pattern: Dependency Injection
- FastAPI's Depends() allows us to inject database sessions into route handlers
- Sessions are automatically created per request and closed after response
- This ensures proper resource management and prevents connection leaks
"""

from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base, Session

from app.core.config import settings


# Create SQLAlchemy engine
# The engine manages the database connection pool
# echo=True logs all SQL statements (useful for development, disable in production)
engine = create_engine(
    str(settings.DATABASE_URL),
    pool_pre_ping=True,  # Verify connections before using them
    pool_size=10,  # Number of connections to keep open
    max_overflow=20,  # Additional connections when pool is exhausted
    echo=settings.DEBUG,  # Log SQL in debug mode
)

# Create SessionLocal class
# Each instance of SessionLocal will be a database session
# autocommit=False: We explicitly control when to commit transactions
# autoflush=False: We explicitly control when to flush changes to DB
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# Create declarative base class for models
# All SQLAlchemy models will inherit from this
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """
    Database Session Dependency
    
    This function is used with FastAPI's Depends() to inject database sessions.
    
    Usage in route handlers:
        @router.get("/users/")
        def get_users(db: Session = Depends(get_db)):
            # db is automatically provided and cleaned up
            return db.query(User).all()
    
    Why use this pattern?
    1. Automatic session management: Session is created and closed automatically
    2. Exception safety: Even if route raises exception, session is properly closed
    3. Testing: Easy to override this dependency in tests with a test database
    4. Clean code: No need to manually manage session lifecycle in every route
    
    Yields:
        Session: A SQLAlchemy database session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        # This ensures the session is always closed, even if an exception occurs
        db.close()


def init_db() -> None:
    """
    Initialize database tables.
    
    This creates all tables defined in SQLAlchemy models.
    In production, use Alembic migrations instead of this function.
    
    Note: Import all models before calling this function so they're registered with Base
    """
    # Import all models here to ensure they're registered with Base
    # This is necessary for Base.metadata.create_all() to work
    from app.models import user  # noqa: F401
    
    Base.metadata.create_all(bind=engine)
