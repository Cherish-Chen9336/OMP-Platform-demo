# 🚀 Quick Start Guide

## Prerequisites Check

Before starting, ensure you have:
- [ ] Docker Desktop installed and running
- [ ] Git configured
- [ ] GitHub account with SSH or Personal Access Token

## Option 1: Docker (Recommended - 5 minutes)

### Step 1: Navigate to Docker Directory
```bash
cd /Users/cherishchen/code/OMP-Project/docker
```

### Step 2: Configure Environment (Optional)
```bash
# Use defaults or customize
cp .env.example .env
# nano .env  # Edit if needed
```

### Step 3: Start Everything
```bash
# Start all services (PostgreSQL + Backend)
docker-compose up -d

# Watch the logs
docker-compose logs -f backend
```

### Step 4: Verify Services
```bash
# Check all services are running
docker-compose ps

# Should see:
# - omp-postgres (healthy)
# - omp-backend (running)
# - omp-frontend (running - placeholder)
```

### Step 5: Test the API
Open in browser: http://localhost:8000/docs

Or test with curl:
```bash
# Health check
curl http://localhost:8000/health

# Should return:
# {"status":"healthy","version":"1.0.0",...}
```

### Step 6: Create First User
```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@example.com",
    "username": "admin",
    "password": "SecurePass123!",
    "full_name": "Admin User",
    "role": "admin"
  }'
```

### ✅ Done! You're running with Docker!

**Next Steps**:
- Explore API at http://localhost:8000/docs
- Check `docker/README.md` for more Docker commands
- Continue to "Development Workflow" below

---

## Option 2: Manual Setup (15 minutes)

### Step 1: Set Up Backend Environment
```bash
cd /Users/cherishchen/code/OMP-Project/backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Fix SSL certificates (macOS)
/Applications/Python\ 3.11/Install\ Certificates.command  # if needed

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 2: Set Up PostgreSQL
```bash
# Install PostgreSQL (if not already installed)
brew install postgresql@15
brew services start postgresql@15

# Create database
createdb omp_db

# Or using psql:
psql postgres -c "CREATE DATABASE omp_db;"
```

### Step 3: Configure Environment
```bash
cd /Users/cherishchen/code/OMP-Project/backend

# Copy environment template
cp .env.example .env

# Generate secret key
openssl rand -hex 32

# Edit .env file
nano .env

# Update these:
# DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/omp_db
# SECRET_KEY=<paste the generated key here>
```

### Step 4: Run Database Migrations
```bash
cd /Users/cherishchen/code/OMP-Project/backend

# Create initial migration
alembic revision --autogenerate -m "Initial migration with users table"

# Apply migrations
alembic upgrade head

# Verify
alembic current
```

### Step 5: Start Backend Server
```bash
cd /Users/cherishchen/code/OMP-Project/backend
source venv/bin/activate

# Start server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Step 6: Test the API
Open: http://localhost:8000/docs

### ✅ Done! You're running locally!

---

## Development Workflow

### Daily Startup

**With Docker:**
```bash
cd docker
docker-compose up -d
docker-compose logs -f backend  # Watch logs
```

**Without Docker:**
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload
```

### Making Code Changes

1. **Edit files** in `backend/app/`
2. **Changes auto-reload** (both Docker and local)
3. **Check logs** for errors
4. **Test in browser**: http://localhost:8000/docs

### Running Tests

```bash
cd backend
source venv/bin/activate  # If not in Docker

# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test
pytest tests/test_auth.py::TestRegistration::test_register_user_success -v

# Run with coverage
pytest --cov=app --cov-report=html
```

### Database Changes

```bash
cd backend

# 1. Modify models in app/models/
# 2. Generate migration
alembic revision --autogenerate -m "Add vendor model"

# 3. Review migration in alembic/versions/
# 4. Apply migration
alembic upgrade head

# To rollback:
alembic downgrade -1
```

### Code Quality

```bash
cd backend

# Format code
black app/ tests/

# Check linting
flake8 app/ tests/

# Type checking
mypy app/
```

---

## Common Tasks

### View API Documentation
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

### Access Database

**With Docker + pgAdmin:**
```bash
cd docker
docker-compose --profile tools up -d
# Open: http://localhost:5050
# Login: admin@example.com / admin
```

**With psql:**
```bash
# Docker
docker-compose exec postgres psql -U postgres -d omp_db

# Local
psql postgresql://postgres:password@localhost:5432/omp_db
```

**With GUI Tools:**
- **TablePlus**: Recommended
- **DBeaver**: Free and open-source
- **DataGrip**: JetBrains IDE

Connection details:
- Host: `localhost`
- Port: `5432`
- Database: `omp_db`
- Username: `postgres`
- Password: `postgres` (Docker) or your password

### View Logs

**Docker:**
```bash
cd docker

# All services
docker-compose logs -f

# Backend only
docker-compose logs -f backend

# Last 100 lines
docker-compose logs --tail=100 backend
```

**Local:**
Logs appear in the terminal where you ran `uvicorn`

### Stop Services

**Docker:**
```bash
cd docker

# Stop (keep data)
docker-compose down

# Stop and remove data
docker-compose down -v
```

**Local:**
Press `Ctrl+C` in the terminal

---

## Troubleshooting

### Port Already in Use

```bash
# Find and kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Find and kill process on port 5432
lsof -ti:5432 | xargs kill -9
```

### Database Connection Failed

**Check PostgreSQL is running:**
```bash
# Local
pg_isready

# Docker
docker-compose ps postgres
```

**Verify DATABASE_URL:**
```bash
cat backend/.env | grep DATABASE_URL
```

### Import Errors

```bash
# Reinstall dependencies
cd backend
source venv/bin/activate
pip install -r requirements.txt

# Or rebuild Docker
cd docker
docker-compose up --build backend
```

### Migrations Failed

```bash
cd backend

# Check current migration
alembic current

# View migration history
alembic history

# Reset database (⚠️ deletes all data)
alembic downgrade base
alembic upgrade head
```

---

## Next Steps

1. ✅ **Backend is running**
2. ✅ **API is accessible**
3. ⏳ **Create your first vendor** (next feature)
4. ⏳ **Set up frontend** (Vue 3)

### Implementing Vendor Module

Follow the pattern established with users:

1. **Create model**: `backend/app/models/vendor.py`
2. **Create schemas**: `backend/app/schemas/vendor.py`
3. **Create repository**: `backend/app/repositories/vendor_repository.py`
4. **Create service**: `backend/app/services/vendor_service.py`
5. **Create endpoints**: `backend/app/api/v1/endpoints/vendors.py`
6. **Add router**: Update `backend/app/api/v1/router.py`
7. **Write tests**: `backend/tests/test_vendors.py`
8. **Create migration**: `alembic revision --autogenerate -m "Add vendors"`

See `backend/README.md` section "Development Workflow" for detailed guide.

---

## Useful Links

- 📚 **Root README**: `/README.md`
- 🔧 **Backend README**: `/backend/README.md`
- 🐳 **Docker README**: `/docker/README.md`
- 📖 **Setup Guide**: `/backend/SETUP_GUIDE.md`
- 🏗️ **Architecture**: `/docs/ARCHITECTURE.md`
- 🔄 **Migration Guide**: `/MIGRATION_GUIDE.md`

---

## Quick Reference

### Essential Commands

```bash
# Docker
cd docker && docker-compose up -d              # Start
cd docker && docker-compose logs -f backend    # Logs
cd docker && docker-compose down               # Stop

# Local
cd backend && source venv/bin/activate         # Activate
uvicorn app.main:app --reload                  # Run
pytest                                          # Test

# Database
alembic upgrade head                           # Migrate
alembic revision --autogenerate -m "..."       # Create migration

# Code Quality
black app/ tests/                              # Format
flake8 app/ tests/                             # Lint
pytest --cov=app                               # Test coverage
```

### URLs
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- pgAdmin: http://localhost:5050

---

**Happy Coding! 🚀**

Need help? Check the documentation files listed above or explore the code - it's heavily commented!
