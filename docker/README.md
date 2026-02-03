# Docker Configuration

Docker Compose configuration for local development of the OMP Project.

## Services

### 1. PostgreSQL (postgres)
- **Image**: `postgres:15-alpine`
- **Port**: `5432`
- **Database**: `omp_db`
- **Credentials**: `postgres/postgres` (change in production!)
- **Volume**: `postgres_data` (persistent storage)

### 2. FastAPI Backend (backend)
- **Build**: From `../backend/Dockerfile`
- **Port**: `8000`
- **Auto-reload**: Enabled in development
- **Migrations**: Runs automatically on startup

### 3. Vue Frontend (frontend)
- **Image**: `node:18-alpine`
- **Port**: `5173` (Vite) or `3000`
- **Status**: Placeholder (to be implemented)

### 4. pgAdmin (pgadmin) - Optional
- **Image**: `dpage/pgadmin4`
- **Port**: `5050`
- **Login**: `admin@example.com` / `admin`
- **Usage**: Start with `--profile tools`

## Quick Start

### 1. Initial Setup

```bash
cd docker

# Copy environment template
cp .env.example .env

# Edit environment variables (optional for local dev)
nano .env
```

### 2. Start All Services

```bash
# Start in foreground (see logs)
docker-compose up

# Start in background
docker-compose up -d

# Start with pgAdmin
docker-compose --profile tools up -d
```

### 3. Access Services

- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **pgAdmin**: http://localhost:5050 (if started with --profile tools)

### 4. View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f postgres

# Last 100 lines
docker-compose logs --tail=100 backend
```

### 5. Stop Services

```bash
# Stop (preserves data)
docker-compose stop

# Stop and remove containers (preserves volumes)
docker-compose down

# Stop and remove everything including volumes (⚠️ deletes database!)
docker-compose down -v
```

## Common Commands

### Database Operations

```bash
# Access PostgreSQL shell
docker-compose exec postgres psql -U postgres -d omp_db

# Run SQL file
docker-compose exec -T postgres psql -U postgres -d omp_db < backup.sql

# Create database backup
docker-compose exec postgres pg_dump -U postgres omp_db > backup.sql

# View database logs
docker-compose logs postgres
```

### Backend Operations

```bash
# Run migrations
docker-compose exec backend alembic upgrade head

# Create new migration
docker-compose exec backend alembic revision --autogenerate -m "Description"

# Run tests
docker-compose exec backend pytest

# Access backend shell
docker-compose exec backend bash

# View backend logs
docker-compose logs -f backend
```

### Container Management

```bash
# List running containers
docker-compose ps

# Restart a service
docker-compose restart backend

# Rebuild after code changes
docker-compose up --build backend

# Remove all containers
docker-compose down

# Remove all containers and volumes
docker-compose down -v
```

## Development Workflow

### Daily Development

1. **Start services**:
   ```bash
   docker-compose up -d
   ```

2. **Check everything is running**:
   ```bash
   docker-compose ps
   ```

3. **View logs** (in separate terminal):
   ```bash
   docker-compose logs -f backend
   ```

4. **Make code changes** - Backend auto-reloads!

5. **Stop when done**:
   ```bash
   docker-compose down
   ```

### After Pulling New Code

```bash
# Rebuild backend if dependencies changed
docker-compose up --build backend

# Run new migrations
docker-compose exec backend alembic upgrade head

# Restart services
docker-compose restart
```

### Database Reset

If you need to start with a fresh database:

```bash
# Stop services
docker-compose down

# Remove database volume
docker volume rm docker_postgres_data

# Start services (creates new database)
docker-compose up -d

# Run migrations
docker-compose exec backend alembic upgrade head
```

## Troubleshooting

### Backend won't start

Check logs:
```bash
docker-compose logs backend
```

Common issues:
- Database not ready → Wait a few seconds and try again
- Port 8000 in use → Stop local backend or change port in docker-compose.yml
- Import errors → Rebuild: `docker-compose up --build backend`

### Database connection refused

```bash
# Check if postgres is running
docker-compose ps postgres

# Check postgres logs
docker-compose logs postgres

# Verify connection from backend
docker-compose exec backend ping postgres
```

### Port conflicts

If ports are already in use:

**Option 1**: Stop local services
```bash
# Stop local postgres
brew services stop postgresql

# Kill process on port 8000
lsof -ti:8000 | xargs kill -9
```

**Option 2**: Change ports in `docker-compose.yml`
```yaml
ports:
  - "8001:8000"  # Use port 8001 instead
```

### Slow performance

```bash
# Check resource usage
docker stats

# Increase Docker resources
# Docker Desktop → Settings → Resources → Memory/CPU
```

### Permission errors

```bash
# Fix permissions on backend directory
chmod -R 755 ../backend

# Rebuild with no cache
docker-compose build --no-cache backend
```

## Environment Variables

### Required Variables (.env)

```bash
# Database
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=omp_db

# Backend
SECRET_KEY=your-secret-key-here
DEBUG=True

# Frontend (when implemented)
VITE_API_BASE_URL=http://localhost:8000
```

### Overriding Variables

You can override any variable when starting:

```bash
docker-compose up -d \
  -e SECRET_KEY=different-key \
  -e DEBUG=False
```

## Production Considerations

⚠️ **This configuration is for development only!**

For production, change:

1. **Database Credentials**: Use strong passwords
2. **SECRET_KEY**: Generate a secure random key
3. **DEBUG**: Set to `False`
4. **Volumes**: Use external volumes or managed databases
5. **Networking**: Use proper network isolation
6. **SSL/TLS**: Add SSL certificates and HTTPS
7. **Auto-reload**: Disable in backend command
8. **Resource Limits**: Add memory and CPU limits

## Network Architecture

```
┌─────────────────────────────────────────────┐
│         Host Machine (localhost)            │
│                                             │
│  ┌──────────────────────────────────────┐  │
│  │        Docker Network                │  │
│  │         (omp-network)                │  │
│  │                                      │  │
│  │  ┌──────────┐    ┌──────────┐      │  │
│  │  │ postgres │    │ backend  │      │  │
│  │  │  :5432   │◄───┤  :8000   │      │  │
│  │  └──────────┘    └──────────┘      │  │
│  │                        │            │  │
│  │  ┌──────────┐         │            │  │
│  │  │ frontend │◄────────┘            │  │
│  │  │  :5173   │                      │  │
│  │  └──────────┘                      │  │
│  │                                      │  │
│  └──────────────────────────────────────┘  │
│                                             │
│  Port Mappings:                             │
│  localhost:5432  → postgres:5432            │
│  localhost:8000  → backend:8000             │
│  localhost:5173  → frontend:5173            │
│  localhost:5050  → pgadmin:80               │
└─────────────────────────────────────────────┘
```

## Additional Tools

### pgAdmin Setup

1. Start with pgAdmin:
   ```bash
   docker-compose --profile tools up -d
   ```

2. Access: http://localhost:5050
   - Email: `admin@example.com`
   - Password: `admin`

3. Add server:
   - Host: `postgres`
   - Port: `5432`
   - Database: `omp_db`
   - Username: `postgres`
   - Password: `postgres`

### Database GUI Alternatives

Instead of pgAdmin, you can use:
- **DBeaver**: Universal database tool
- **TablePlus**: Modern database GUI
- **DataGrip**: JetBrains database IDE
- **psql**: Command-line (included in postgres container)

Connect with:
- Host: `localhost`
- Port: `5432`
- Database: `omp_db`
- Username: `postgres`
- Password: `postgres`

---

**Status**: ✅ Ready for Development
**Last Updated**: 2024-01-15
