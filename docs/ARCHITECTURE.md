# OMP Architecture Documentation

## System Overview

The Operation Management Platform (OMP) is a full-stack web application designed to manage cloud service reseller operations.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                        Client Layer                         │
│                   (Web Browser / Mobile)                    │
└──────────────────────────┬──────────────────────────────────┘
                           │ HTTPS
┌──────────────────────────▼──────────────────────────────────┐
│                     Frontend Layer                          │
│                    Vue 3 + Vue Admin                        │
│                                                             │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  │
│  │  Auth    │  │  Users   │  │ Vendors  │  │ Orders   │  │
│  │  Module  │  │  Module  │  │  Module  │  │  Module  │  │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘  │
│                                                             │
│  ┌────────────────────────────────────────────────────┐   │
│  │           Pinia State Management                    │   │
│  └────────────────────────────────────────────────────┘   │
└──────────────────────────┬──────────────────────────────────┘
                           │ REST API (JSON)
┌──────────────────────────▼──────────────────────────────────┐
│                      Backend Layer                          │
│                  FastAPI (Python 3.11+)                     │
│                                                             │
│  ┌────────────────────────────────────────────────────┐   │
│  │              API Endpoints (v1)                     │   │
│  │  /auth, /users, /vendors, /customers, /orders      │   │
│  └─────────────────────┬──────────────────────────────┘   │
│                        │                                    │
│  ┌─────────────────────▼──────────────────────────────┐   │
│  │              Service Layer                          │   │
│  │        (Business Logic & Validation)                │   │
│  └─────────────────────┬──────────────────────────────┘   │
│                        │                                    │
│  ┌─────────────────────▼──────────────────────────────┐   │
│  │            Repository Layer                         │   │
│  │           (Data Access & ORM)                       │   │
│  └─────────────────────┬──────────────────────────────┘   │
└────────────────────────┼──────────────────────────────────┘
                         │ SQLAlchemy
┌────────────────────────▼──────────────────────────────────┐
│                    Database Layer                         │
│                   PostgreSQL 15+                          │
│                                                           │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌─────────┐ │
│  │  users   │  │ vendors  │  │customers │  │ orders  │ │
│  └──────────┘  └──────────┘  └──────────┘  └─────────┘ │
└───────────────────────────────────────────────────────────┘
```

## Backend Architecture

### Layered Architecture Pattern

```
┌─────────────────────────────────────────────────┐
│             API Layer (Endpoints)               │
│  - HTTP request/response handling               │
│  - Input validation (Pydantic)                  │
│  - Authentication & authorization               │
│  - Error handling                               │
└────────────────┬────────────────────────────────┘
                 │ Dependencies
┌────────────────▼────────────────────────────────┐
│            Service Layer                        │
│  - Business logic                               │
│  - Transaction management                       │
│  - Validation rules                             │
│  - Orchestration                                │
└────────────────┬────────────────────────────────┘
                 │ Database Operations
┌────────────────▼────────────────────────────────┐
│          Repository Layer                       │
│  - CRUD operations                              │
│  - Query building                               │
│  - Data mapping                                 │
│  - Database access                              │
└────────────────┬────────────────────────────────┘
                 │ ORM
┌────────────────▼────────────────────────────────┐
│           Database (PostgreSQL)                 │
└─────────────────────────────────────────────────┘
```

### Component Details

#### 1. API Layer (`app/api/`)
- **Endpoints**: Define REST API routes
- **Dependencies**: Provide reusable dependencies (auth, db session)
- **Validation**: Pydantic schemas for request/response
- **Documentation**: Auto-generated OpenAPI docs

#### 2. Service Layer (`app/services/`)
- **Business Logic**: Core application logic
- **Transactions**: Manage database transactions
- **Validation**: Business rule validation
- **Orchestration**: Coordinate multiple repositories

#### 3. Repository Layer (`app/repositories/`)
- **Data Access**: Abstract database operations
- **Query Building**: Construct complex queries
- **CRUD Operations**: Create, Read, Update, Delete
- **Database Independence**: Isolate ORM details

#### 4. Models Layer (`app/models/`)
- **ORM Models**: SQLAlchemy database models
- **Relationships**: Define table relationships
- **Constraints**: Database constraints
- **Indexes**: Performance optimization

#### 5. Schemas Layer (`app/schemas/`)
- **Validation**: Pydantic input validation
- **Serialization**: Convert between Python and JSON
- **Documentation**: API documentation
- **Type Safety**: Runtime type checking

## Authentication & Authorization

### JWT Authentication Flow

```
┌──────────┐                  ┌──────────┐
│  Client  │                  │  Server  │
└────┬─────┘                  └────┬─────┘
     │                             │
     │  1. POST /auth/login        │
     │  (email + password)         │
     ├────────────────────────────>│
     │                             │
     │                        2. Validate
     │                        credentials
     │                             │
     │  3. JWT Token               │
     │<────────────────────────────┤
     │                             │
     │  4. GET /users/me           │
     │  (Authorization: Bearer)    │
     ├────────────────────────────>│
     │                             │
     │                        5. Verify
     │                        token
     │                             │
     │  6. User Data               │
     │<────────────────────────────┤
     │                             │
```

### Role-Based Access Control (RBAC)

```
┌──────────────┐
│  SUPERADMIN  │  - Full system access
└──────┬───────┘
       │ inherits
┌──────▼───────┐
│    ADMIN     │  - Manage users & system
└──────┬───────┘
       │ inherits
┌──────▼───────┐
│   MANAGER    │  - Manage team & resources
└──────┬───────┘
       │ inherits
┌──────▼───────┐
│     USER     │  - Basic access
└──────────────┘
```

## Database Schema

### Core Entities

```sql
-- Users Table
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(50) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    is_active BOOLEAN DEFAULT true,
    is_superuser BOOLEAN DEFAULT false,
    role VARCHAR(20) DEFAULT 'user',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Vendors Table (Planned)
CREATE TABLE vendors (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    code VARCHAR(20) UNIQUE NOT NULL,
    contact_email VARCHAR(255),
    contact_phone VARCHAR(20),
    address TEXT,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Customers Table (Planned)
CREATE TABLE customers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    code VARCHAR(20) UNIQUE NOT NULL,
    contact_email VARCHAR(255),
    contact_phone VARCHAR(20),
    address TEXT,
    is_active BOOLEAN DEFAULT true,
    created_by INTEGER REFERENCES users(id),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Orders Table (Planned)
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    order_number VARCHAR(50) UNIQUE NOT NULL,
    customer_id INTEGER REFERENCES customers(id),
    vendor_id INTEGER REFERENCES vendors(id),
    status VARCHAR(20) DEFAULT 'pending',
    total_amount DECIMAL(10, 2),
    created_by INTEGER REFERENCES users(id),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

## API Design

### RESTful API Structure

```
/api/v1/
├── /auth
│   ├── POST   /register     - Register new user
│   ├── POST   /login        - Login user
│   ├── POST   /login-json   - Login with JSON
│   ├── GET    /me           - Get current user
│   └── POST   /test-token   - Test token validity
├── /users
│   ├── GET    /             - List users
│   ├── POST   /             - Create user
│   ├── GET    /{id}         - Get user
│   ├── PUT    /{id}         - Update user
│   └── DELETE /{id}         - Delete user
├── /vendors (Planned)
│   ├── GET    /             - List vendors
│   ├── POST   /             - Create vendor
│   ├── GET    /{id}         - Get vendor
│   ├── PUT    /{id}         - Update vendor
│   └── DELETE /{id}         - Delete vendor
├── /customers (Planned)
│   └── ...
└── /orders (Planned)
    └── ...
```

### API Response Format

```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "johndoe",
  "full_name": "John Doe",
  "is_active": true,
  "role": "user",
  "created_at": "2024-01-15T10:30:00",
  "updated_at": "2024-01-15T10:30:00"
}
```

### Error Response Format

```json
{
  "detail": "User with id 999 not found"
}
```

## Frontend Architecture (Planned)

### Component Structure

```
src/
├── layouts/
│   ├── DefaultLayout.vue    - Main layout with sidebar/header
│   └── AuthLayout.vue       - Layout for login/register
├── views/
│   ├── auth/
│   │   ├── Login.vue
│   │   └── Register.vue
│   ├── users/
│   │   ├── UserList.vue
│   │   ├── UserDetail.vue
│   │   └── UserForm.vue
│   ├── vendors/
│   │   └── ...
│   └── Dashboard.vue
├── components/
│   ├── common/
│   │   ├── Table.vue
│   │   ├── Form.vue
│   │   └── Modal.vue
│   └── features/
│       ├── UserTable.vue
│       └── VendorCard.vue
├── stores/
│   ├── auth.ts             - Authentication state
│   ├── user.ts             - User management state
│   └── vendor.ts           - Vendor management state
└── api/
    ├── auth.ts             - Auth API calls
    ├── users.ts            - User API calls
    └── vendors.ts          - Vendor API calls
```

## Security Considerations

### Backend Security
- ✅ Password hashing (bcrypt)
- ✅ JWT token authentication
- ✅ Role-based access control
- ✅ SQL injection prevention (ORM)
- ✅ CORS configuration
- ⏳ Rate limiting (TODO)
- ⏳ Input sanitization (TODO)
- ⏳ API key management (TODO)

### Frontend Security
- ⏳ XSS prevention
- ⏳ CSRF protection
- ⏳ Secure token storage
- ⏳ HTTPS enforcement
- ⏳ Content Security Policy

## Scalability Considerations

### Current (MVP)
- Single server deployment
- Direct database connection
- Session-based caching

### Future Enhancements
- Load balancing
- Database replication
- Redis caching
- Message queue (Celery)
- Microservices architecture
- CDN for static assets

## Deployment Architecture (Planned)

```
┌──────────────────────────────────────────┐
│           Load Balancer (Nginx)          │
└─────────────┬────────────────────────────┘
              │
       ┌──────┴──────┐
       │             │
┌──────▼─────┐ ┌────▼──────┐
│  Frontend  │ │  Frontend │
│   Server   │ │   Server  │
└────────────┘ └───────────┘
       │             │
       └──────┬──────┘
              │
┌─────────────▼────────────────────────────┐
│           API Gateway                     │
└─────────────┬────────────────────────────┘
              │
       ┌──────┴──────┐
       │             │
┌──────▼─────┐ ┌────▼──────┐
│  Backend   │ │  Backend  │
│   Server   │ │   Server  │
└──────┬─────┘ └────┬──────┘
       │             │
       └──────┬──────┘
              │
┌─────────────▼────────────────────────────┐
│         PostgreSQL (Primary)              │
│         + Read Replicas                   │
└───────────────────────────────────────────┘
```

## Monitoring & Logging

### Planned Monitoring
- Application performance monitoring (APM)
- Error tracking (Sentry)
- Database monitoring
- API rate monitoring
- User activity tracking

### Planned Logging
- Structured logging (JSON)
- Log aggregation (ELK stack)
- Audit logging
- Security event logging

---

**Last Updated**: 2024-01-15
**Version**: 1.0.0
**Status**: MVP Architecture
