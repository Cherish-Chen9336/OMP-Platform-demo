"""
User Repository Module

The Repository Pattern provides an abstraction layer over data access.
It encapsulates the logic required to access data sources.

Why use Repository Pattern?
1. Separation of Concerns: Database logic separate from business logic
2. Testability: Easy to mock repositories in tests
3. Maintainability: Changes to data access don't affect business logic
4. Reusability: Common queries defined once, used everywhere
5. Database Independence: Easier to switch databases if needed

Repository vs Direct ORM Usage:
- Repository: user_repo.get_by_email(email)
- Direct ORM: db.query(User).filter(User.email == email).first()

The repository approach is cleaner and more maintainable.
"""

from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.core.security import get_password_hash


class UserRepository:
    """
    User Repository
    
    Handles all database operations for User model.
    Each method corresponds to a specific database operation.
    
    This class follows the Repository Pattern, providing a clean API
    for data access without exposing SQLAlchemy details to business logic.
    """
    
    def __init__(self, db: Session):
        """
        Initialize repository with database session.
        
        Args:
            db: SQLAlchemy database session
        """
        self.db = db
    
    def get_by_id(self, user_id: int) -> Optional[User]:
        """
        Get user by ID.
        
        Args:
            user_id: User's primary key
        
        Returns:
            User object if found, None otherwise
        
        SQL equivalent: SELECT * FROM users WHERE id = ?
        """
        return self.db.query(User).filter(User.id == user_id).first()
    
    def get_by_email(self, email: str) -> Optional[User]:
        """
        Get user by email address.
        
        Args:
            email: User's email address
        
        Returns:
            User object if found, None otherwise
        
        Note: Email is indexed for fast lookups
        SQL equivalent: SELECT * FROM users WHERE email = ?
        """
        return self.db.query(User).filter(User.email == email).first()
    
    def get_by_username(self, username: str) -> Optional[User]:
        """
        Get user by username.
        
        Args:
            username: User's username
        
        Returns:
            User object if found, None otherwise
        
        SQL equivalent: SELECT * FROM users WHERE username = ?
        """
        return self.db.query(User).filter(User.username == username).first()
    
    def get_by_email_or_username(self, identifier: str) -> Optional[User]:
        """
        Get user by email or username.
        
        Useful for login where user can provide either.
        
        Args:
            identifier: Email or username
        
        Returns:
            User object if found, None otherwise
        
        SQL equivalent: 
        SELECT * FROM users WHERE email = ? OR username = ?
        """
        return self.db.query(User).filter(
            or_(User.email == identifier, User.username == identifier)
        ).first()
    
    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        include_inactive: bool = False
    ) -> list[User]:
        """
        Get all users with pagination.
        
        Args:
            skip: Number of records to skip (for pagination)
            limit: Maximum number of records to return
            include_inactive: Whether to include inactive users
        
        Returns:
            List of User objects
        
        Pagination example:
        - Page 1 (first 10): skip=0, limit=10
        - Page 2 (next 10): skip=10, limit=10
        - Page 3 (next 10): skip=20, limit=10
        
        SQL equivalent:
        SELECT * FROM users WHERE is_active = true 
        ORDER BY created_at DESC LIMIT ? OFFSET ?
        """
        query = self.db.query(User)
        
        if not include_inactive:
            query = query.filter(User.is_active == True)
        
        return query.order_by(User.created_at.desc()).offset(skip).limit(limit).all()
    
    def create(self, user_create: UserCreate) -> User:
        """
        Create a new user.
        
        Args:
            user_create: Pydantic schema with user data
        
        Returns:
            Created User object with generated ID
        
        Process:
        1. Hash the password
        2. Create User model instance
        3. Add to session (staging area)
        4. Commit (execute INSERT)
        5. Refresh (get generated ID and defaults)
        
        Note: Password is hashed here so it's never stored in plain text
        """
        # Hash password before storing
        hashed_password = get_password_hash(user_create.password)
        
        # Create user instance
        db_user = User(
            email=user_create.email,
            username=user_create.username,
            full_name=user_create.full_name,
            hashed_password=hashed_password,
            role=user_create.role,
            is_active=True,
            is_superuser=(user_create.role.value == "superadmin")
        )
        
        # Add to database
        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)  # Refresh to get generated ID and timestamps
        
        return db_user
    
    def update(self, user: User, user_update: UserUpdate) -> User:
        """
        Update an existing user.
        
        Args:
            user: Existing User object to update
            user_update: Pydantic schema with update data
        
        Returns:
            Updated User object
        
        Process:
        1. Only update fields that were provided (exclude_unset)
        2. Hash password if it was changed
        3. Update model attributes
        4. Commit changes
        
        This follows PATCH semantics (partial update).
        """
        # Get only the fields that were actually set in the request
        update_data = user_update.model_dump(exclude_unset=True)
        
        # Hash password if it's being updated
        if "password" in update_data:
            hashed_password = get_password_hash(update_data["password"])
            del update_data["password"]
            update_data["hashed_password"] = hashed_password
        
        # Update user attributes
        for field, value in update_data.items():
            setattr(user, field, value)
        
        # Commit changes
        self.db.commit()
        self.db.refresh(user)
        
        return user
    
    def delete(self, user: User) -> None:
        """
        Hard delete a user.
        
        Args:
            user: User object to delete
        
        Warning: This permanently deletes the user from database.
        Consider soft delete (setting is_active=False) instead.
        
        SQL equivalent: DELETE FROM users WHERE id = ?
        """
        self.db.delete(user)
        self.db.commit()
    
    def soft_delete(self, user: User) -> User:
        """
        Soft delete a user (set is_active=False).
        
        Args:
            user: User object to deactivate
        
        Returns:
            Updated User object
        
        Soft delete advantages:
        - Data retained for audit purposes
        - Can be reactivated if needed
        - Maintains referential integrity
        - Safer than hard delete
        """
        user.is_active = False
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def exists_by_email(self, email: str) -> bool:
        """
        Check if user exists with given email.
        
        Args:
            email: Email to check
        
        Returns:
            True if user exists, False otherwise
        
        More efficient than get_by_email() when you only need
        to check existence without fetching the full object.
        """
        return self.db.query(User).filter(User.email == email).first() is not None
    
    def exists_by_username(self, username: str) -> bool:
        """
        Check if user exists with given username.
        
        Args:
            username: Username to check
        
        Returns:
            True if user exists, False otherwise
        """
        return self.db.query(User).filter(User.username == username).first() is not None
