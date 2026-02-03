"""
API Router Aggregator Module

This module combines all API endpoints into a single router.
It provides a central place to organize and version the API.

Why aggregate routers?
1. Modularity: Each resource has its own endpoint file
2. Versioning: Easy to create v2, v3 of API
3. Organization: Clear API structure
4. Maintainability: Easy to add/remove endpoint groups
"""

from fastapi import APIRouter

from app.api.v1.endpoints import auth, users


# Create main API router for v1
# All v1 endpoints will be prefixed with /api/v1
api_router = APIRouter()


# Include authentication endpoints
# These will be available at /api/v1/auth/*
api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["Authentication"],
)


# Include user management endpoints
# These will be available at /api/v1/users/*
api_router.include_router(
    users.router,
    prefix="/users",
    tags=["Users"],
)


# Add more routers here as you build more modules:
#
# api_router.include_router(
#     vendors.router,
#     prefix="/vendors",
#     tags=["Vendors"],
# )
#
# api_router.include_router(
#     customers.router,
#     prefix="/customers",
#     tags=["Customers"],
# )
#
# api_router.include_router(
#     orders.router,
#     prefix="/orders",
#     tags=["Orders"],
# )
