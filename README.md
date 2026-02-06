# OMP Platform - Cloud Service Reseller Management

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688.svg)
![Vue](https://img.shields.io/badge/vue-3.x-green.svg)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-14+-336791.svg)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

> A modern full-stack platform for cloud service resellers to manage vendors, customers, orders, billing, and financial reconciliation.

⚠️ **Demo/Learning Project** - This is an educational project demonstrating modern full-stack development practices. Not production-ready without proper security hardening.

---

## 🎯 What is OMP?

**OMP (Operation Management Platform)** helps cloud service resellers manage their entire business operation:

### Core Modules

| Module | Description |
|--------|-------------|
| 💼 **Vendor Management** | Track cloud providers (AWS, GCP, Azure, etc.), product SKUs, and pricing policies |
| 👥 **Customer & CRM** | Manage enterprise clients, contacts, opportunities, and sales pipeline |
| 📦 **Order Management** | Handle quotes, orders, renewals, and margin calculations |
| 💰 **Billing & Reconciliation** | Import vendor bills, generate customer invoices, and match costs |
| 💵 **Finance** | Track account receivables, payments, and financial reporting |
| 📊 **Reports & Analytics** | Revenue analysis, margin tracking, and customer insights |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         OMP Platform                            │
├──────────────────────┬──────────────────────────────────────────┤
│                      │                                          │
│   Vue 3 Frontend     │         FastAPI Backend                  │
│   ┌──────────────┐   │      ┌──────────────────────┐           │
│   │ Ant Design   │   │      │  FastAPI + Uvicorn   │           │
│   │ Vue Components│  │      │  ┌────────────────┐  │           │
│   ├──────────────┤   │      │  │  API Layer     │  │           │
│   │ Pinia Store  │   │      │  ├────────────────┤  │           │
│   ├──────────────┤   │      │  │ Service Layer  │  │           │
│   │ Vue Router   │   │      │  ├────────────────┤  │           │
│   ├──────────────┤   │      │  │ Repository     │  │           │
│   │ Axios Client │◄──┼──────┼─►│ Layer          │  │           │
│   └──────────────┘   │      │  ├────────────────┤  │           │
│                      │      │  │ SQLAlchemy ORM │  │           │
│   Vite Build Tool    │      │  └────────────────┘  │           │
│                      │      │                       │           │
└──────────────────────┴──────┴───────────┬───────────┘           │
                                          │                        │
                                          ↓                        │
                                 ┌────────────────┐               │
                                 │   PostgreSQL   │               │
                                 │   Database     │               │
                                 │  ┌──────────┐  │               │
                                 │  │ 18 Tables│  │               │
                                 │  │ +Indexes │  │               │
                                 │  │ +FKeys   │  │               │
                                 │  └──────────┘  │               │
                                 └────────────────┘               │
```

### Technology Stack

**Backend:**
- **[FastAPI](https://fastapi.tiangolo.com/)** - Modern, fast Python web framework
- **[SQLAlchemy 2.0](https://www.sqlalchemy.org/)** - Async ORM with full type hints
- **[Alembic](https://alembic.sqlalchemy.org/)** - Database migration tool
- **[Pydantic](https://docs.pydantic.dev/)** - Data validation using Python type hints
- **[PostgreSQL](https://www.postgresql.org/)** - Advanced open source relational database
- **JWT** - Secure token-based authentication
- **Uvicorn** - Lightning-fast ASGI server

**Frontend:**
- **[Vue 3](https://vuejs.org/)** - Progressive JavaScript framework with Composition API
- **[Vite](https://vitejs.dev/)** - Next-generation frontend build tool
- **[Ant Design Vue](https://antdv.com/)** - Enterprise-class UI design system
- **[Pinia](https://pinia.vuejs.org/)** - Intuitive Vue state management
- **[TypeScript](https://www.typescriptlang.org/)** - Type-safe JavaScript
- **[Vue Router 4](https://router.vuejs.org/)** - Official router for Vue.js

**DevOps:**
- **Docker & Docker Compose** - Containerization and orchestration
- **PostgreSQL 14** - Production-grade database

---

## 🚀 Quick Start

### Prerequisites

Choose one of the following setups:

**Option A: Docker (Recommended - Easiest)**
- Docker Desktop 20+
- Docker Compose 2+

**Option B: Manual Setup**
- Python 3.11+
- Node.js 18+
- pnpm 8+ (or npm/yarn)
- PostgreSQL 14+

---

### Option 1: Docker Setup (Recommended)

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/OMP-Project.git
cd OMP-Project

# 2. Set up environment variables
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env.local

# 3. Edit backend/.env with your configuration
# At minimum, change:
#   - SECRET_KEY (generate with: openssl rand -hex 32)
#   - FIRST_SUPERUSER_PASSWORD

# 4. Start all services with Docker
cd docker
docker-compose up -d

# 5. Wait for services to be healthy (30-60 seconds)
docker-compose ps

# 6. Run database migrations
docker-compose exec backend alembic upgrade head

# 7. (Optional) Seed demo data
docker-compose exec backend python scripts/seed_demo_data.py

# 8. Access the application
# Frontend: http://localhost:5173
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Option 2: Manual Setup

#### Backend Setup

```bash
cd backend

# 1. Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up environment
cp .env.example .env
# Edit .env with your database URL and secret key

# 4. Create database
createdb omp_dev
# Or: psql -U postgres -c "CREATE DATABASE omp_dev;"

# 5. Run migrations
alembic upgrade head

# 6. (Optional) Seed demo data
python scripts/seed_demo_data.py

# 7. Start development server
uvicorn app.main:app --reload --port 8000
```

#### Frontend Setup

```bash
cd frontend

# 1. Install pnpm (if not installed)
npm install -g pnpm

# 2. Install dependencies
pnpm install

# 3. Set up environment
cp .env.example .env.local
# Edit .env.local if your backend is not on http://localhost:8000

# 4. Start development server
pnpm dev:antd

# Application will be available at http://localhost:5666 (or next available port)
```

---

## 🔑 Default Login Credentials

For demo purposes only:

- **Email**: `test@omp.com`
- **Password**: `Test123456`

⚠️ **IMPORTANT**: 
- These are demo credentials for local testing only
- Change immediately if deploying anywhere accessible
- See `backend/scripts/seed_demo_data.py` to modify demo data

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [API Documentation](http://localhost:8000/docs) | Interactive OpenAPI docs (when backend is running) |
| [Architecture Overview](docs/ARCHITECTURE.md) | System design and layered architecture explanation |
| [Database Schema](docs/DATABASE_SCHEMA.md) | Complete ER diagrams and table specifications |
| [Migration Guide](backend/MIGRATION_GUIDE.md) | Database setup and migration instructions |
| [Security Policy](SECURITY.md) | Security guidelines and vulnerability reporting |
| [Contributing Guide](CONTRIBUTING.md) | How to contribute to this project |

---

## 🛠️ Development

### Project Structure

```
OMP-Project/
├── backend/                    # FastAPI backend
│   ├── app/
│   │   ├── api/               # API endpoints
│   │   │   └── v1/           
│   │   │       └── endpoints/ # Auth, vendors, customers, orders, etc.
│   │   ├── core/              # Core functionality
│   │   │   ├── config.py      # Configuration management
│   │   │   ├── database.py    # Database session handling
│   │   │   └── security.py    # JWT and password hashing
│   │   ├── models/            # SQLAlchemy models
│   │   │   ├── user.py
│   │   │   ├── vendor.py
│   │   │   ├── customer.py
│   │   │   ├── order.py
│   │   │   ├── billing.py
│   │   │   └── finance.py
│   │   ├── schemas/           # Pydantic schemas
│   │   ├── services/          # Business logic layer
│   │   └── repositories/      # Data access layer
│   ├── alembic/               # Database migrations
│   ├── tests/                 # Pytest test suite
│   └── scripts/               # Utility scripts
│
├── frontend/                  # Vue 3 frontend
│   ├── apps/
│   │   └── web-antd/         # Main Ant Design Vue app
│   │       ├── src/
│   │       │   ├── api/      # API client layer
│   │       │   ├── views/    # Page components
│   │       │   │   ├── vendors/
│   │       │   │   ├── customers/
│   │       │   │   ├── orders/
│   │       │   │   ├── billing/
│   │       │   │   └── finance/
│   │       │   ├── store/    # Pinia stores
│   │       │   ├── router/   # Vue Router config
│   │       │   └── locales/  # i18n translations
│   │       └── package.json
│   └── packages/             # Shared packages
│
├── docker/                    # Docker configuration
│   ├── docker-compose.yml
│   └── .env.example
│
└── docs/                      # Documentation
    ├── ARCHITECTURE.md
    └── DATABASE_SCHEMA.md
```

### Running Tests

**Backend Tests:**
```bash
cd backend
source venv/bin/activate

# Run all tests
pytest

# Run with coverage
pytest --cov=app tests/

# Run specific test file
pytest tests/test_auth.py -v
```

**Frontend Tests:**
```bash
cd frontend

# Run unit tests (if implemented)
pnpm test

# Run linter
pnpm lint

# Type checking
pnpm type-check
```

### Database Migrations

```bash
cd backend
source venv/bin/activate

# Create a new migration
alembic revision --autogenerate -m "Description of changes"

# Review the generated migration in alembic/versions/

# Apply migrations
alembic upgrade head

# Rollback last migration
alembic downgrade -1

# View migration history
alembic history
```

---

## 📖 Features

### ✅ Implemented (MVP Phase)

- ✅ User authentication with JWT tokens
- ✅ Complete database schema (18 models, 7 business modules)
- ✅ Vendor management module (CRUD ready)
- ✅ Customer management with CRM features
- ✅ Product SKU catalog
- ✅ Order management with margin calculation
- ✅ Resource inventory tracking
- ✅ Billing models (vendor bills, customer bills)
- ✅ Finance models (receivables, payments, invoices)
- ✅ Reconciliation framework
- ✅ Responsive dashboard UI
- ✅ Multi-language support (EN/CN)

### 🚧 In Progress

- 🚧 CRUD API endpoints for all modules
- 🚧 Frontend CRUD pages for vendors
- 🚧 Frontend CRUD pages for customers
- 🚧 Order creation and approval workflow

### 📋 Planned Features

- ⏳ Billing reconciliation automation
- ⏳ Payment tracking and reminders
- ⏳ Advanced reporting and analytics
- ⏳ Email notifications
- ⏳ File upload (bills, invoices)
- ⏳ Export to Excel/PDF
- ⏳ Customer self-service portal
- ⏳ API rate limiting
- ⏳ Two-factor authentication (2FA)
- ⏳ Audit logging
- ⏳ Webhook integrations
- ⏳ Mobile responsive design

---

## 🔒 Security

### ⚠️ Important Security Warnings

This project is **NOT production-ready** by default. It's designed for learning and demonstration.

**Before deploying to any environment accessible from the internet:**

#### Critical Security Tasks

- [ ] **Change all default credentials**
  - Admin password
  - Database passwords
  - Generate strong `SECRET_KEY`: `openssl rand -hex 32`

- [ ] **Enable HTTPS/TLS**
  - Use reverse proxy (nginx/Caddy) with SSL certificates
  - Redirect all HTTP to HTTPS
  - Use HSTS headers

- [ ] **Secure database access**
  - Use strong passwords (16+ characters)
  - Enable SSL/TLS for database connections
  - Restrict database access by IP whitelist
  - Regular encrypted backups

- [ ] **API security**
  - Implement rate limiting (e.g., 100 requests/minute)
  - Add request size limits
  - Enable CORS properly (no `*` in production)
  - Implement API authentication on all endpoints
  - Add input validation and sanitization

- [ ] **Application security**
  - Set `DEBUG=False` in production
  - Implement audit logging for sensitive operations
  - Add CSRF protection
  - Configure security headers (CSP, X-Frame-Options, etc.)
  - Regular security audits
  - Keep all dependencies updated

- [ ] **Infrastructure**
  - Set up monitoring and alerting
  - Implement proper logging (no sensitive data in logs)
  - Use secrets management (AWS Secrets Manager, HashiCorp Vault)
  - Regular vulnerability scans
  - Disaster recovery plan
  - Automated backups

See [SECURITY.md](SECURITY.md) for comprehensive security guidelines.

---

## 🎓 Learning Resources

This project demonstrates:

### Backend Patterns
- ✅ **Layered Architecture** (API → Service → Repository → Database)
- ✅ **Dependency Injection** with FastAPI `Depends()`
- ✅ **Repository Pattern** for data access abstraction
- ✅ **SQLAlchemy 2.0** with async support and type hints
- ✅ **Pydantic V2** for request/response validation
- ✅ **JWT Authentication** with secure password hashing (bcrypt)
- ✅ **Database Migrations** with Alembic
- ✅ **OpenAPI/Swagger** automatic documentation
- ✅ **Error Handling** with proper HTTP exceptions
- ✅ **CORS Configuration** for frontend-backend communication

### Frontend Patterns
- ✅ **Vue 3 Composition API** with `<script setup>`
- ✅ **TypeScript** for type safety
- ✅ **Pinia** for state management
- ✅ **Axios Interceptors** for auth token injection
- ✅ **Vue Router Guards** for authentication checks
- ✅ **Component-based Architecture**
- ✅ **i18n** for internationalization
- ✅ **Form Validation** with Zod/Vben Form

### Database Design
- ✅ **Relational Modeling** with proper foreign keys
- ✅ **Indexing Strategy** for performance
- ✅ **Audit Fields** (created_at, updated_at, created_by, updated_by)
- ✅ **Soft Delete** pattern (is_deleted, deleted_at)
- ✅ **Enum Types** for data consistency
- ✅ **Decimal Types** for financial accuracy
- ✅ **Bidirectional Relationships** with `back_populates`
- ✅ **Check Constraints** for data validation

---

## 🤝 Contributing

Contributions are welcome! This is a learning project and we appreciate:

- 🐛 Bug reports
- 💡 Feature suggestions  
- 🔧 Code improvements
- 📚 Documentation updates
- 🧪 Test coverage
- 🌐 Translations

Please read [CONTRIBUTING.md](CONTRIBUTING.md) for:
- Code style guidelines
- Commit message conventions
- Pull request process
- Development workflow

---

## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

This means you can:
- ✅ Use commercially
- ✅ Modify
- ✅ Distribute
- ✅ Use privately

With conditions:
- ⚠️ Include license and copyright notice
- ⚠️ No warranty or liability

---

## 🙏 Acknowledgments

- Frontend based on [Vue Vben Admin](https://github.com/vbenjs/vue-vben-admin) - Excellent Vue 3 admin template
- Inspired by real-world cloud service reseller business needs
- Built as a comprehensive learning project for modern full-stack development

Special thanks to:
- FastAPI community for excellent documentation
- Vue.js team for the progressive framework
- All open source contributors

---

## 📧 Support & Contact

### Getting Help

- 📖 Check the [documentation](docs/)
- 🐛 Report bugs via [GitHub Issues](https://github.com/YOUR_USERNAME/OMP-Project/issues)
- 💬 Ask questions in [Discussions](https://github.com/YOUR_USERNAME/OMP-Project/discussions)
- 📧 Email: your.email@example.com

### Project Links

- **GitHub**: [https://github.com/YOUR_USERNAME/OMP-Project](https://github.com/YOUR_USERNAME/OMP-Project)
- **API Documentation**: [http://localhost:8000/docs](http://localhost:8000/docs) (when running)

---

## 🗺️ Roadmap

### Phase 1: MVP Foundation ✅
- [x] Project structure and architecture
- [x] User authentication
- [x] Complete database schema
- [x] Frontend-backend integration

### Phase 2: Core Features (Current)
- [ ] Vendor CRUD API + UI
- [ ] Customer CRUD API + UI
- [ ] Order management API + UI
- [ ] Basic reporting

### Phase 3: Advanced Features
- [ ] Billing reconciliation automation
- [ ] File upload and processing
- [ ] Email notifications
- [ ] Advanced analytics
- [ ] Customer portal

### Phase 4: Production Ready
- [ ] Comprehensive test coverage (>80%)
- [ ] Security hardening
- [ ] Performance optimization
- [ ] CI/CD pipeline
- [ ] Monitoring and logging
- [ ] Production deployment guide

---

## 📊 Project Stats

- **Backend**: ~5,000 lines of Python code
- **Frontend**: ~15,000 lines of TypeScript/Vue code
- **Database**: 18 models, 60+ fields, 7 business modules
- **API Endpoints**: 20+ (growing)
- **Test Coverage**: 40% (target: 80%+)

---

## ❓ FAQ

<details>
<summary><b>Q: Is this production-ready?</b></summary>

No, this is a learning/demo project. Before production use:
- Implement comprehensive security (see SECURITY.md)
- Add thorough test coverage
- Set up monitoring and logging
- Conduct security audit
- Follow the production deployment checklist
</details>

<details>
<summary><b>Q: Can I use this for my business?</b></summary>

Yes! It's MIT licensed. However:
- You MUST implement proper security measures
- Thoroughly test all features
- Customize to your business needs
- Consider hiring a security expert for review
</details>

<details>
<summary><b>Q: Why Python 3.11+ specifically?</b></summary>

The code uses Python 3.11+ features:
- Native union types (`str | None` instead of `Optional[str]`)
- Better async performance
- Improved error messages
- Type hint improvements
</details>

<details>
<summary><b>Q: Can I use MySQL instead of PostgreSQL?</b></summary>

Yes, but you'll need to:
- Update `DATABASE_URL` in `.env`
- Install MySQL driver (`pip install pymysql`)
- Test migrations (some PostgreSQL-specific features may need adjustments)
- Update enum types (PostgreSQL native enums vs. MySQL VARCHAR)
</details>

<details>
<summary><b>Q: How do I deploy to production?</b></summary>

Recommended approach:
1. Use a PaaS (Heroku, Railway, Render, AWS Elastic Beanstalk)
2. Or containerize with Docker + Kubernetes
3. Set up CI/CD with GitHub Actions
4. Use managed PostgreSQL (AWS RDS, GCP Cloud SQL, Supabase)
5. Configure environment variables in your hosting platform
6. Enable HTTPS and configure domains
7. Set up monitoring (Sentry, DataDog, etc.)

We'll add detailed deployment guides in the future.
</details>

---

## 🐛 Known Issues

- ⚠️ No rate limiting on API endpoints
- ⚠️ Limited test coverage (40%)
- ⚠️ No email notifications yet
- ⚠️ No file upload validation
- ⚠️ Demo credentials in test files
- ⚠️ No automated backups

See [GitHub Issues](https://github.com/YOUR_USERNAME/OMP-Project/issues) for full list.

---

## 📝 Changelog

### v0.1.0 (2026-02-06)
- Initial release
- Basic authentication system
- Complete database schema
- Frontend-backend integration
- Docker support

---

## ⭐ Show Your Support

If you find this project helpful for learning or your business, please consider:

- ⭐ **Star this repository** on GitHub
- 🍴 **Fork it** and build something amazing
- 📢 **Share it** with others who might benefit
- 💬 **Provide feedback** to help improve the project
- 🤝 **Contribute** code, docs, or ideas

---

<div align="center">

**Built with ❤️ for the developer community**

[Report Bug](https://github.com/YOUR_USERNAME/OMP-Project/issues) · 
[Request Feature](https://github.com/YOUR_USERNAME/OMP-Project/issues) · 
[Contribute](CONTRIBUTING.md)

</div>
