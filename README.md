# Operation Management Platform (OMP)

A full-stack cloud service reseller management platform built with FastAPI (Backend) and Vue 3 (Frontend).

## 🏗️ Project Structure

```
OMP-Project/
├── backend/              # FastAPI backend application
│   ├── app/             # Application code
│   ├── alembic/         # Database migrations
│   ├── tests/           # Test suite
│   ├── Dockerfile       # Backend container
│   └── requirements.txt # Python dependencies
├── frontend/            # Vue 3 + Vue Admin (Coming Soon)
│   └── (To be implemented)
├── docker/              # Docker configuration
│   ├── docker-compose.yml
│   ├── init-db.sh
│   └── .env.example
├── docs/                # Project documentation
└── README.md           # This file
```

## 🚀 Quick Start

### Prerequisites

- Docker Desktop (recommended) OR
- Python 3.11+, PostgreSQL, Node.js 18+

### Option 1: Docker (Recommended for Development)

```bash
# 1. Clone the repository
git clone https://github.com/Cherish-Chen9336/OMP-Project.git
cd OMP-Project

# 2. Set up environment
cd docker
cp .env.example .env
# Edit .env with your configuration

# 3. Start all services
docker-compose up -d

# 4. Check services are running
docker-compose ps

# 5. Access the application
# - Backend API: http://localhost:8000
# - API Docs: http://localhost:8000/docs
# - pgAdmin: http://localhost:5050 (optional)
```

### Option 2: Manual Setup

#### Backend Setup
```bash
# Navigate to backend
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env with your PostgreSQL credentials

# Run migrations
alembic upgrade head

# Start server
uvicorn app.main:app --reload
```

#### Frontend Setup (Coming Soon)
```bash
cd frontend
# Will be implemented with Vue 3 + Vue Admin
```

## 📚 Documentation

### Backend Documentation
- [Backend README](./backend/README.md) - Detailed backend documentation
- [Setup Guide](./backend/SETUP_GUIDE.md) - Step-by-step setup instructions
- [Project Summary](./backend/PROJECT_SUMMARY.md) - Architecture overview
- [API Docs](http://localhost:8000/docs) - Interactive API documentation (when running)

### Architecture
```
┌─────────────────────────────────────────────────┐
│                   Frontend                      │
│            Vue 3 + Vue Admin                    │
│         (Port 5173 / 3000)                      │
└────────────────┬────────────────────────────────┘
                 │ HTTP/REST
┌────────────────▼────────────────────────────────┐
│              Backend API                        │
│               FastAPI                           │
│            (Port 8000)                          │
├─────────────────────────────────────────────────┤
│           Business Logic                        │
│   Services → Repositories → Models              │
└────────────────┬────────────────────────────────┘
                 │ SQLAlchemy
┌────────────────▼────────────────────────────────┐
│             PostgreSQL                          │
│            (Port 5432)                          │
└─────────────────────────────────────────────────┘
```

## 🎯 Features

### Implemented
- ✅ User authentication (JWT)
- ✅ Role-based access control (USER, MANAGER, ADMIN, SUPERADMIN)
- ✅ User management CRUD
- ✅ Database migrations with Alembic
- ✅ Comprehensive test suite
- ✅ Docker support
- ✅ API documentation (Swagger/ReDoc)

### Recently Added
- ✅ Frontend setup (Vue Vben Admin 5.5.9)

### Planned
- ⏳ Vendor management
- ⏳ Customer management
- ⏳ Order management
- ⏳ Billing & invoicing
- ⏳ Reconciliation system
- ⏳ Commission tracking
- ⏳ Reporting & analytics
- ⏳ Email notifications
- ⏳ File uploads
- ⏳ Audit logging

## 🛠️ Tech Stack

### Backend
- **Framework**: FastAPI 0.109.0
- **Language**: Python 3.11+
- **Database**: PostgreSQL 15
- **ORM**: SQLAlchemy 2.0
- **Migrations**: Alembic
- **Authentication**: JWT (python-jose)
- **Testing**: pytest, httpx
- **Documentation**: OpenAPI (Swagger/ReDoc)

### Frontend
- **Framework**: Vue 3 (Composition API)
- **Admin Template**: Vue Vben Admin 5.5.9
- **UI Library**: Ant Design Vue / Element Plus
- **Build Tool**: Vite 6
- **State Management**: Pinia
- **HTTP Client**: Axios
- **TypeScript**: Full support

### DevOps
- **Containerization**: Docker
- **Orchestration**: Docker Compose
- **Database Tool**: pgAdmin 4

## 🔧 Development

### Running with Docker

```bash
# Start all services
cd docker
docker-compose up

# Start in background
docker-compose up -d

# View logs
docker-compose logs -f backend

# Stop services
docker-compose down

# Rebuild after code changes
docker-compose up --build

# Start with pgAdmin (database management)
docker-compose --profile tools up
```

### Running Tests

```bash
# Backend tests
cd backend
pytest

# With coverage
pytest --cov=app --cov-report=html

# Specific test file
pytest tests/test_auth.py -v
```

### Database Management

```bash
# Create new migration
cd backend
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1

# View migration history
alembic history
```

### Code Quality

```bash
cd backend

# Format code
black app/ tests/

# Lint code
flake8 app/ tests/

# Type checking
mypy app/
```

## 📊 Project Status

| Component | Status | Progress |
|-----------|--------|----------|
| Backend API | ✅ Complete | 100% |
| Authentication | ✅ Complete | 100% |
| User Management | ✅ Complete | 100% |
| Database Setup | ✅ Complete | 100% |
| Docker Setup | ✅ Complete | 100% |
| Frontend Setup | ✅ Complete | 100% |
| Frontend Customization | 🚧 In Progress | 20% |
| Vendor Module | ⏳ Not Started | 0% |
| Customer Module | ⏳ Not Started | 0% |
| Order Module | ⏳ Not Started | 0% |
| Billing Module | ⏳ Not Started | 0% |

## 🔐 Security

- Password hashing with bcrypt
- JWT token authentication
- Role-based access control (RBAC)
- Environment-based configuration
- SQL injection protection (SQLAlchemy ORM)
- CORS configuration
- Secure headers

**Production Checklist:**
- [ ] Change SECRET_KEY in production
- [ ] Use HTTPS/TLS
- [ ] Enable rate limiting
- [ ] Set up proper logging
- [ ] Configure production database
- [ ] Set up backup strategy
- [ ] Enable monitoring (Sentry, etc.)
- [ ] Review and restrict CORS origins

## 📝 Environment Variables

### Backend
```bash
DATABASE_URL=postgresql://user:pass@localhost:5432/dbname
SECRET_KEY=your-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
DEBUG=False
BACKEND_CORS_ORIGINS=http://localhost:3000
```

### Frontend (Coming Soon)
```bash
VITE_API_BASE_URL=http://localhost:8000
NODE_ENV=production
```

## 🤝 Contributing

1. Create a feature branch: `git checkout -b feature/vendor-management`
2. Make your changes
3. Add tests for new features
4. Run tests: `pytest`
5. Format code: `black app/ tests/`
6. Commit: `git commit -m "Add vendor management"`
7. Push: `git push origin feature/vendor-management`
8. Create Pull Request

## 📄 License

Copyright © 2024. All rights reserved.

## 👥 Team

- **Developer**: Frontend Engineer transitioning to Full-Stack
- **Project**: Cloud Service Reseller Management Platform

## 📞 Support

- **Documentation**: Check [backend/README.md](./backend/README.md)
- **API Docs**: http://localhost:8000/docs
- **Issues**: GitHub Issues

## 🗺️ Roadmap

### Phase 1: Foundation (Completed ✅)
- [x] Backend project setup
- [x] User authentication & authorization
- [x] Database migrations
- [x] Docker configuration
- [x] Testing infrastructure

### Phase 2: Frontend Setup (In Progress 🚧)
- [ ] Vue 3 project setup
- [ ] Vue Admin integration
- [ ] Authentication UI
- [ ] User management UI
- [ ] API integration

### Phase 3: Core Business Modules
- [ ] Vendor management
- [ ] Customer management
- [ ] Order management
- [ ] Product catalog

### Phase 4: Financial Operations
- [ ] Billing system
- [ ] Invoice generation
- [ ] Payment tracking
- [ ] Reconciliation

### Phase 5: Advanced Features
- [ ] Commission tracking
- [ ] Reporting & analytics
- [ ] Email notifications
- [ ] File uploads
- [ ] Audit logging

### Phase 6: Production Ready
- [ ] Performance optimization
- [ ] Security audit
- [ ] Deployment automation
- [ ] Monitoring & logging
- [ ] Documentation completion

---

**Built with ❤️ using FastAPI and Vue 3**
