# Operation Management Platform - Backend

A comprehensive FastAPI-based backend for managing cloud service reseller operations, including vendors, customers, orders, billing, reconciliation, and commissions.

## 🏗️ Tech Stack

- **Framework**: FastAPI 0.109.0
- **Python**: 3.11+
- **Database**: PostgreSQL
- **ORM**: SQLAlchemy 2.0
- **Migration**: Alembic
- **Authentication**: JWT (python-jose)
- **Password Hashing**: bcrypt (passlib)
- **Testing**: pytest, httpx
- **Code Quality**: black, flake8, mypy

## 📁 Project Structure

```
omp-backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app entry point
│   ├── core/
│   │   ├── config.py          # Settings & configuration
│   │   ├── security.py        # JWT & password hashing
│   │   └── database.py        # Database connection
│   ├── api/
│   │   ├── deps.py            # Dependency injection
│   │   └── v1/
│   │       ├── router.py      # API router aggregator
│   │       └── endpoints/
│   │           ├── auth.py    # Authentication endpoints
│   │           └── users.py   # User management endpoints
│   ├── models/
│   │   ├── base.py            # Base model with common fields
│   │   └── user.py            # User SQLAlchemy model
│   ├── schemas/
│   │   └── user.py            # Pydantic schemas
│   ├── services/
│   │   └── user_service.py    # Business logic layer
│   └── repositories/
│       └── user_repository.py # Data access layer
├── alembic/                    # Database migrations
│   ├── versions/              # Migration files
│   └── env.py                 # Alembic configuration
├── tests/
│   ├── conftest.py            # Pytest fixtures
│   └── test_auth.py           # Authentication tests
├── .env.example               # Environment variables template
├── .gitignore
├── requirements.txt
├── pytest.ini
├── alembic.ini
└── README.md
```

## 🚀 Getting Started

### Prerequisites

- Python 3.11 or higher
- PostgreSQL 12 or higher
- pip and virtualenv

### 1. Clone the Repository

```bash
cd /path/to/OMP-Project/omp-backend
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

**Note**: If you encounter SSL certificate issues on macOS, run:
```bash
# Option 1: Install certificates for Python
/Applications/Python\ 3.11/Install\ Certificates.command

# Option 2: Use pip with --trusted-host
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org -r requirements.txt
```

Standard installation:
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Set Up Environment Variables

```bash
cp .env.example .env
```

Edit `.env` and configure:

```bash
# Database (use your PostgreSQL credentials)
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/omp_db

# Generate a secure secret key
SECRET_KEY=your-secret-key-here  # Generate with: openssl rand -hex 32

# Application
DEBUG=True
BACKEND_CORS_ORIGINS=http://localhost:3000,http://localhost:8080
```

### 5. Create PostgreSQL Database

```bash
# Connect to PostgreSQL
psql -U postgres

# Create database
CREATE DATABASE omp_db;

# Exit psql
\q
```

### 6. Run Database Migrations

```bash
# Generate initial migration
alembic revision --autogenerate -m "Initial migration with users table"

# Apply migration
alembic upgrade head
```

### 7. Run the Application

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **API**: http://localhost:8000
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## 📚 API Documentation

### Authentication Endpoints

#### Register New User
```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "johndoe",
    "password": "SecurePass123!",
    "full_name": "John Doe"
  }'
```

#### Login (Get JWT Token)
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user@example.com&password=SecurePass123!"
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

#### Get Current User Profile
```bash
curl -X GET "http://localhost:8000/api/v1/auth/me" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### User Management Endpoints

#### List All Users (Admin Only)
```bash
curl -X GET "http://localhost:8000/api/v1/users/?skip=0&limit=10" \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN"
```

#### Get Specific User
```bash
curl -X GET "http://localhost:8000/api/v1/users/1" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

#### Update User
```bash
curl -X PUT "http://localhost:8000/api/v1/users/1" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "John Smith"
  }'
```

#### Delete User (Admin Only)
```bash
curl -X DELETE "http://localhost:8000/api/v1/users/1" \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN"
```

## 🧪 Testing

### Run All Tests
```bash
pytest
```

### Run Specific Test File
```bash
pytest tests/test_auth.py
```

### Run Tests with Coverage
```bash
pytest --cov=app --cov-report=html
```

### Run Tests by Marker
```bash
# Run only unit tests
pytest -m unit

# Run only authentication tests
pytest -m auth
```

## 🏛️ Architecture

### Layered Architecture

The application follows a clean layered architecture:

```
┌─────────────────────┐
│   API Endpoints     │  ← HTTP request/response handling
├─────────────────────┤
│   Service Layer     │  ← Business logic
├─────────────────────┤
│  Repository Layer   │  ← Data access
├─────────────────────┤
│     Database        │  ← PostgreSQL
└─────────────────────┘
```

**Benefits:**
- **Separation of Concerns**: Each layer has a specific responsibility
- **Testability**: Easy to mock layers for testing
- **Maintainability**: Changes in one layer don't affect others
- **Reusability**: Business logic can be reused across endpoints

### Dependency Injection

FastAPI's `Depends()` enables dependency injection:

```python
@router.get("/users/")
def get_users(
    db: Session = Depends(get_db),           # Database session
    current_user: User = Depends(get_current_user)  # Authenticated user
):
    # Dependencies are automatically injected
    return UserService(db).get_all_users()
```

**Benefits:**
- Automatic resource management
- Easy testing (override dependencies)
- Clear declaration of requirements

## 🔐 Security

### Password Security
- Passwords are hashed using bcrypt
- Minimum 8 characters required
- Never stored in plain text
- Hashing is slow by design (prevents brute force)

### JWT Authentication
- Tokens expire after 30 minutes (configurable)
- Tokens are signed with SECRET_KEY
- Tokens contain user ID, not sensitive data
- Use HTTPS in production to prevent token interception

### Role-Based Access Control (RBAC)
- **USER**: Regular user access
- **MANAGER**: Team management access
- **ADMIN**: Administrative access
- **SUPERADMIN**: System-level access

### Best Practices
1. Always use HTTPS in production
2. Keep SECRET_KEY secure and random
3. Rotate SECRET_KEY periodically
4. Use strong passwords
5. Implement rate limiting (TODO)
6. Enable CORS only for trusted origins

## 📊 Database Migrations

### Create a New Migration
```bash
# Auto-generate migration based on model changes
alembic revision --autogenerate -m "Add vendor model"
```

### Apply Migrations
```bash
# Apply all pending migrations
alembic upgrade head

# Apply specific migration
alembic upgrade <revision_id>
```

### Rollback Migrations
```bash
# Rollback one migration
alembic downgrade -1

# Rollback to specific revision
alembic downgrade <revision_id>
```

### View Migration History
```bash
alembic history
alembic current
```

## 🛠️ Development Workflow

### Adding a New Feature Module (e.g., Vendors)

1. **Create Model** (`app/models/vendor.py`)
```python
from app.core.database import Base
from app.models.base import BaseModel

class Vendor(Base, BaseModel):
    __tablename__ = "vendors"
    
    name = Column(String(100), nullable=False)
    # ... other fields
```

2. **Create Schemas** (`app/schemas/vendor.py`)
```python
from pydantic import BaseModel

class VendorCreate(BaseModel):
    name: str
    # ... other fields
```

3. **Create Repository** (`app/repositories/vendor_repository.py`)
```python
class VendorRepository:
    def get_by_id(self, vendor_id: int) -> Vendor:
        # Data access logic
```

4. **Create Service** (`app/services/vendor_service.py`)
```python
class VendorService:
    def create_vendor(self, vendor_create: VendorCreate) -> Vendor:
        # Business logic
```

5. **Create Endpoints** (`app/api/v1/endpoints/vendors.py`)
```python
@router.post("/")
def create_vendor(vendor: VendorCreate):
    # Endpoint logic
```

6. **Register Router** (`app/api/v1/router.py`)
```python
from app.api.v1.endpoints import vendors

api_router.include_router(
    vendors.router,
    prefix="/vendors",
    tags=["Vendors"],
)
```

7. **Create Migration**
```bash
alembic revision --autogenerate -m "Add vendors table"
alembic upgrade head
```

8. **Write Tests** (`tests/test_vendors.py`)
```python
def test_create_vendor(client, auth_headers):
    response = client.post("/api/v1/vendors/", ...)
    assert response.status_code == 201
```

## 🔍 Code Quality

### Format Code
```bash
black app/ tests/
```

### Lint Code
```bash
flake8 app/ tests/
```

### Type Checking
```bash
mypy app/
```

### Pre-commit Checks (Recommended)
```bash
# Install pre-commit
pip install pre-commit

# Set up git hooks
pre-commit install

# Run manually
pre-commit run --all-files
```

## 🐛 Troubleshooting

### SSL Certificate Issues (macOS)
```bash
/Applications/Python\ 3.11/Install\ Certificates.command
```

### Database Connection Issues
- Check PostgreSQL is running: `pg_isready`
- Verify DATABASE_URL in `.env`
- Check PostgreSQL logs: `tail -f /usr/local/var/log/postgres.log`

### Import Errors
```bash
# Make sure you're in the virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Migration Issues
```bash
# Reset migrations (development only!)
alembic downgrade base
alembic upgrade head

# Or drop and recreate database
dropdb omp_db
createdb omp_db
alembic upgrade head
```

## 📝 Next Steps

### Immediate Tasks
1. ✅ Set up backend project structure
2. ✅ Implement user authentication
3. ⏳ Create Vendor module
4. ⏳ Create Customer module
5. ⏳ Create Order module
6. ⏳ Implement billing system
7. ⏳ Add reconciliation features
8. ⏳ Implement commission tracking

### Future Enhancements
- [ ] Add email verification
- [ ] Implement password reset
- [ ] Add API rate limiting
- [ ] Set up Redis for caching
- [ ] Add background tasks (Celery)
- [ ] Implement file upload
- [ ] Add audit logging
- [ ] Set up monitoring (Prometheus/Grafana)
- [ ] Add API versioning strategy
- [ ] Implement GraphQL endpoint
- [ ] Add WebSocket support
- [ ] Set up CI/CD pipeline

## 📄 License

Copyright © 2024. All rights reserved.

## 👥 Contributing

When contributing:
1. Follow the existing code structure
2. Add type hints to all functions
3. Write docstrings for all functions
4. Add tests for new features
5. Update documentation
6. Run code quality checks before committing

## 🙋 Support

For questions or issues:
1. Check the API documentation at `/docs`
2. Review this README
3. Check existing tests for examples
4. Consult the inline code comments

---

**Happy Coding! 🚀**
