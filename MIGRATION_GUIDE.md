# Migration Guide: Reorganizing to Monorepo Structure

This guide documents the reorganization from a single backend directory to a monorepo structure with separate backend, frontend, docker, and docs directories.

## What Changed

### Old Structure
```
OMP-Project/
├── omp-backend/
│   ├── app/
│   ├── alembic/
│   ├── tests/
│   └── ...
└── .git/
```

### New Structure
```
OMP-Project/
├── backend/           # Moved from omp-backend/
│   ├── app/
│   ├── alembic/
│   ├── tests/
│   ├── Dockerfile     # NEW
│   └── ...
├── frontend/          # NEW - For Vue 3
│   └── README.md
├── docker/            # NEW - Docker configuration
│   ├── docker-compose.yml
│   ├── init-db.sh
│   └── .env.example
├── docs/              # NEW - Documentation
│   └── ARCHITECTURE.md
├── README.md          # NEW - Root README
└── .git/
```

## Migration Steps (Already Completed)

The following steps have already been executed:

### 1. ✅ Created Directory Structure
```bash
mkdir -p backend frontend docker docs
```

### 2. ✅ Moved Backend Files
```bash
rsync -av --exclude='venv' omp-backend/ backend/
rm -rf omp-backend
```

### 3. ✅ Created Docker Configuration
- `backend/Dockerfile` - Backend container image
- `backend/.dockerignore` - Files to exclude from Docker build
- `docker/docker-compose.yml` - Multi-service orchestration
- `docker/init-db.sh` - Database initialization script
- `docker/.env.example` - Environment variables template

### 4. ✅ Created Documentation
- `README.md` - Root README for monorepo
- `frontend/README.md` - Frontend placeholder and plan
- `docs/ARCHITECTURE.md` - System architecture documentation
- `MIGRATION_GUIDE.md` - This file

## What You Need to Do Now

### Step 1: Update Your Local Environment

If you had a virtual environment in the old location:

```bash
cd backend

# Remove old venv if it exists (it may have moved)
rm -rf venv

# Create new venv
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Update Environment Configuration

```bash
cd backend

# Copy environment template
cp .env.example .env

# Edit with your settings
nano .env  # or your preferred editor
```

### Step 3: Verify Database Connection

If you were using a local PostgreSQL:

```bash
cd backend
source venv/bin/activate

# Test database connection
psql $DATABASE_URL -c "SELECT 1"

# Or run migrations to test
alembic upgrade head
```

### Step 4: Test the Application

#### Option A: Run Locally
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload
```

Visit: http://localhost:8000/docs

#### Option B: Run with Docker
```bash
cd docker
cp .env.example .env
docker-compose up
```

Visit: http://localhost:8000/docs

### Step 5: Commit the Changes

```bash
cd /Users/cherishchen/code/OMP-Project

# Check status
git status

# Add all new files
git add .

# Commit the reorganization
git commit -m "Reorganize project into monorepo structure

- Move backend code to backend/ directory
- Add Docker configuration for local development
- Create frontend/ directory for Vue 3
- Add comprehensive documentation
- Set up docker-compose with PostgreSQL, backend, frontend services
- Add architecture documentation"

# Push to GitHub
git push origin main
```

## Updated Commands Reference

### Running the Backend

**Old way:**
```bash
cd omp-backend
source venv/bin/activate
uvicorn app.main:app --reload
```

**New way:**
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload
```

### Database Migrations

**Old way:**
```bash
cd omp-backend
alembic upgrade head
```

**New way:**
```bash
cd backend
alembic upgrade head
```

### Running Tests

**Old way:**
```bash
cd omp-backend
pytest
```

**New way:**
```bash
cd backend
pytest
```

### Docker Commands

**NEW - Using Docker Compose:**
```bash
cd docker

# Start all services
docker-compose up

# Start in background
docker-compose up -d

# View logs
docker-compose logs -f backend

# Stop services
docker-compose down

# Rebuild after changes
docker-compose up --build
```

## IDE Configuration Updates

### VS Code

If you had workspace settings in `.vscode/`, you may need to update paths:

**Old `settings.json`:**
```json
{
  "python.defaultInterpreterPath": "${workspaceFolder}/omp-backend/venv/bin/python"
}
```

**New `settings.json`:**
```json
{
  "python.defaultInterpreterPath": "${workspaceFolder}/backend/venv/bin/python",
  "python.testing.pytestPath": "${workspaceFolder}/backend/venv/bin/pytest"
}
```

### PyCharm

Update your project interpreter:
1. File → Settings → Project → Python Interpreter
2. Add interpreter from: `backend/venv/bin/python`

## Import Paths

All Python imports remain the same! No changes needed in code:
```python
from app.core.config import settings  # Still works!
from app.models.user import User       # Still works!
```

The directory structure change doesn't affect Python imports because we still run from the `backend/` directory.

## Environment Variables

Database URL and other settings remain the same. Just make sure your `.env` file is in the `backend/` directory:

```bash
backend/.env          # ✅ Correct location
omp-backend/.env      # ❌ Old location (removed)
```

## Docker Benefits

The new Docker setup provides:

1. **Consistent Environment**: Same setup on every machine
2. **PostgreSQL Included**: No need to install separately
3. **Easy Setup**: `docker-compose up` and you're running
4. **pgAdmin Included**: Database management UI (with `--profile tools`)
5. **Frontend Ready**: Placeholder for Vue 3 frontend

## Troubleshooting

### Issue: "Module not found" errors

**Solution**: Make sure you're in the `backend/` directory and venv is activated:
```bash
cd backend
source venv/bin/activate
python -c "import app"
```

### Issue: Database connection fails

**Solution**: Update DATABASE_URL in `backend/.env`:
```bash
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/omp_db
```

### Issue: Docker container won't start

**Solution**: Check Docker logs:
```bash
cd docker
docker-compose logs backend
```

### Issue: Port already in use

**Solution**: Stop the service using the port:
```bash
# For backend (port 8000)
lsof -ti:8000 | xargs kill -9

# For PostgreSQL (port 5432)
lsof -ti:5432 | xargs kill -9
```

## Next Steps

After migration is complete:

1. ✅ Test backend still works
2. ✅ Commit and push changes
3. ⏳ Set up frontend (Vue 3)
4. ⏳ Implement vendor management
5. ⏳ Add frontend-backend integration

## Questions?

- Check the root `README.md` for overview
- Check `backend/README.md` for backend details
- Check `docs/ARCHITECTURE.md` for system design
- Check `backend/SETUP_GUIDE.md` for detailed setup

---

**Migration Status**: ✅ Complete
**Date**: 2024-01-15
**Impact**: Directory structure only - no code changes required
