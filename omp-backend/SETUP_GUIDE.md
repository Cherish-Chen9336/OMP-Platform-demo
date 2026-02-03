# Quick Setup Guide

## Step-by-Step Setup Instructions

### 1. Fix SSL Certificate Issue (macOS only)

If you see SSL certificate errors during pip install, run:

```bash
# This installs SSL certificates for Python
/Applications/Python\ 3.11/Install\ Certificates.command
```

Or find your Python installation:
```bash
ls /Applications/ | grep Python
# Then run: /Applications/Python\ X.XX/Install\ Certificates.command
```

### 2. Install Dependencies

```bash
cd /Users/cherishchen/code/OMP-Project/omp-backend

# Activate virtual environment
source venv/bin/activate

# Install packages
pip install --upgrade pip
pip install -r requirements.txt
```

If SSL issues persist, use:
```bash
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org -r requirements.txt
```

### 3. Set Up PostgreSQL

**Install PostgreSQL** (if not already installed):
```bash
# Using Homebrew
brew install postgresql@15
brew services start postgresql@15

# Or download from https://www.postgresql.org/download/
```

**Create Database**:
```bash
# Connect to PostgreSQL
psql postgres

# Create database
CREATE DATABASE omp_db;

# Create user (optional)
CREATE USER omp_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE omp_db TO omp_user;

# Exit
\q
```

### 4. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env file
nano .env  # or use your favorite editor
```

**Update these values in .env**:
```bash
# Generate secret key
openssl rand -hex 32
# Copy the output and paste it as SECRET_KEY

# Update database URL with your credentials
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/omp_db
```

### 5. Run Database Migrations

```bash
# Generate initial migration
alembic revision --autogenerate -m "Initial migration with users table"

# Apply migration
alembic upgrade head

# Verify migration was applied
alembic current
```

### 6. Start the Application

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

You should see:
```
✓ Database tables created (development mode)
✓ Operation Management Platform v1.0.0 started
✓ API documentation available at /docs
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 7. Test the API

Open your browser and visit:
- **Swagger UI**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

Or use curl:
```bash
# Health check
curl http://localhost:8000/health

# Register a new user
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@example.com",
    "username": "admin",
    "password": "SecurePass123!",
    "full_name": "Admin User",
    "role": "admin"
  }'

# Login
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@example.com&password=SecurePass123!"

# Save the token from the response, then:
export TOKEN="your_access_token_here"

# Get current user
curl -X GET "http://localhost:8000/api/v1/auth/me" \
  -H "Authorization: Bearer $TOKEN"
```

### 8. Run Tests

```bash
# Install test dependencies (should already be installed)
pip install pytest pytest-asyncio httpx

# Run tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_auth.py -v
```

## Common Issues and Solutions

### Issue: "ModuleNotFoundError: No module named 'app'"

**Solution**: Make sure you're in the project root and virtual environment is activated:
```bash
cd /Users/cherishchen/code/OMP-Project/omp-backend
source venv/bin/activate
python -c "import sys; print(sys.path)"
```

### Issue: "psycopg2 installation fails"

**Solution**: Install PostgreSQL development files:
```bash
# macOS
brew install postgresql

# Or use binary package (already in requirements.txt)
pip install psycopg2-binary
```

### Issue: "Database connection failed"

**Solution**: 
1. Check PostgreSQL is running: `pg_isready`
2. Verify DATABASE_URL in .env
3. Test connection: `psql postgresql://postgres:password@localhost:5432/omp_db`

### Issue: "Alembic can't find models"

**Solution**: Make sure all models are imported in `alembic/env.py`:
```python
from app.models.user import User  # noqa: F401
# Add new models here
```

## Development Tips

### Auto-reload on Code Changes

The `--reload` flag enables auto-reload:
```bash
uvicorn app.main:app --reload
```

### Check Code Quality

```bash
# Format code
black app/ tests/

# Check linting
flake8 app/ tests/

# Type checking
mypy app/
```

### Database Management

```bash
# Reset database (development only!)
alembic downgrade base
alembic upgrade head

# Or recreate from scratch
dropdb omp_db
createdb omp_db
alembic upgrade head
```

### Interactive API Testing

Use the Swagger UI at http://localhost:8000/docs:
1. Click "Authorize" button
2. Register a new user
3. Login to get token
4. Paste token in authorization dialog
5. Try protected endpoints

## Next Steps

1. ✅ Backend is set up and running
2. 📝 Review the code structure (see README.md)
3. 🔨 Start implementing Vendor module (see README.md "Development Workflow")
4. 🎨 Set up frontend (Vue 3 + Vue Admin)
5. 🔗 Connect frontend to backend API

## Need Help?

- Read the full README.md
- Check API documentation at `/docs`
- Review the code comments (they're extensive!)
- Look at test files for usage examples

Happy coding! 🚀
