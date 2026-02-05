"""
FastAPI Application Entry Point

This is the main application file that:
1. Creates FastAPI application instance
2. Configures middleware (CORS, etc.)
3. Includes API routers
4. Sets up event handlers
5. Defines health check endpoints

How FastAPI Works:
- FastAPI is built on top of Starlette (web framework) and Pydantic (validation)
- It uses Python type hints for automatic validation and documentation
- Provides automatic OpenAPI (Swagger) documentation
- Async support for high performance

Application Structure:
┌─────────────────────────┐
│      main.py           │  ← FastAPI app (THIS FILE)
├─────────────────────────┤
│    api/v1/router.py    │  ← Route aggregator
├─────────────────────────┤
│  endpoints/*.py        │  ← Route handlers
├─────────────────────────┤
│    services/*.py       │  ← Business logic
├─────────────────────────┤
│   repositories/*.py    │  ← Data access
├─────────────────────────┤
│      Database          │
└─────────────────────────┘
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.database import engine, Base
from app.api.v1.router import api_router


# Create FastAPI application instance
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="""
    # Operation Management Platform API
    
    A comprehensive platform for managing cloud service reseller operations.
    
    ## Features
    
    * **Authentication**: JWT-based authentication
    * **User Management**: Full CRUD operations for users
    * **Role-Based Access Control**: User, Manager, Admin, SuperAdmin roles
    * **Vendors Management**: (Coming soon)
    * **Customers Management**: (Coming soon)
    * **Orders Management**: (Coming soon)
    * **Billing & Reconciliation**: (Coming soon)
    
    ## Authentication
    
    1. Register a new account at `/api/v1/auth/register`
    2. Login at `/api/v1/auth/login` to get JWT token
    3. Include token in subsequent requests:
       ```
       Authorization: Bearer <your_token>
       ```
    
    ## API Documentation
    
    - **Swagger UI**: [/docs](/docs)
    - **ReDoc**: [/redoc](/redoc)
    - **OpenAPI JSON**: [/openapi.json](/openapi.json)
    """,
    docs_url="/docs",  # Swagger UI
    redoc_url="/redoc",  # ReDoc UI
    openapi_url="/openapi.json",
    debug=settings.DEBUG,
)


# Configure CORS (Cross-Origin Resource Sharing)
# This allows frontend applications to make requests to the API
# Essential for web applications where frontend and backend are on different domains
# In development mode with no CORS origins configured, allow all origins
cors_origins = settings.BACKEND_CORS_ORIGINS if settings.BACKEND_CORS_ORIGINS else ["*"] if settings.DEBUG else []
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,  # Frontend URLs
    allow_credentials=True,  # Allow cookies
    allow_methods=["*"],  # Allow all HTTP methods (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],  # Allow all headers
)


# Include API router
# All routes defined in api_router will be prefixed with /api/v1
app.include_router(
    api_router,
    prefix=settings.API_V1_PREFIX,
)


# Health check endpoint
@app.get("/health", tags=["Health"])
def health_check() -> dict:
    """
    Health check endpoint.
    
    Used by:
    - Load balancers to check if service is up
    - Monitoring systems to track uptime
    - Container orchestration (Kubernetes, Docker Swarm)
    
    Returns:
        Status message
    """
    return {
        "status": "healthy",
        "version": settings.VERSION,
        "project": settings.PROJECT_NAME,
    }


# Root endpoint
@app.get("/", tags=["Root"])
def root() -> dict:
    """
    Root endpoint with API information.
    
    Returns:
        Welcome message and API links
    """
    return {
        "message": f"Welcome to {settings.PROJECT_NAME} API",
        "version": settings.VERSION,
        "docs": "/docs",
        "redoc": "/redoc",
        "health": "/health",
    }


# Startup event handler
@app.on_event("startup")
async def startup_event():
    """
    Execute on application startup.
    
    Use this for:
    - Database connection verification
    - Initializing caches
    - Loading configuration
    - Setting up background tasks
    
    Note: In production, use Alembic migrations instead of create_all()
    """
    # Database tables are created via Alembic migrations
    # See docker-compose.yml: alembic upgrade head
    # Removed create_all() to avoid conflicts with Alembic
    print("✓ Using Alembic for database migrations")
    
    print(f"✓ {settings.PROJECT_NAME} v{settings.VERSION} started")
    print(f"✓ API documentation available at /docs")


# Shutdown event handler
@app.on_event("shutdown")
async def shutdown_event():
    """
    Execute on application shutdown.
    
    Use this for:
    - Closing database connections
    - Cleaning up resources
    - Graceful shutdown of background tasks
    """
    print(f"✓ {settings.PROJECT_NAME} shutting down...")


# Global exception handler (optional)
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """
    Global exception handler for unhandled errors.
    
    In production, you might want to:
    - Log errors to external service (Sentry, etc.)
    - Hide error details from users
    - Return generic error messages
    
    Args:
        request: The incoming request
        exc: The exception that was raised
    
    Returns:
        JSON error response
    """
    if settings.DEBUG:
        # In debug mode, show full error details
        import traceback
        return JSONResponse(
            status_code=500,
            content={
                "detail": str(exc),
                "type": type(exc).__name__,
                "traceback": traceback.format_exc(),
            },
        )
    else:
        # In production, hide error details
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"},
        )


# Run with: uvicorn app.main:app --reload
# The app instance is what uvicorn looks for when starting the server
