"""
Models Package

This module exports all SQLAlchemy models and enums for the OMP system.
Importing from this module ensures all models are registered with SQLAlchemy
and available for migrations, queries, and relationships.

Why import all models here?
1. SQLAlchemy needs to know about all models before creating tables
2. Alembic migrations auto-detect changes by inspecting Base.metadata
3. Centralized imports make it easier to use models throughout the app
4. Ensures relationship bidirectionality works correctly

Usage:
    from app.models import User, Vendor, Order, Customer
    from app.models import OrderStatus, VendorType, CustomerLevel
"""

# Base classes
from app.models.base import BaseModel

# User model (authentication)
from app.models.user import User

# Enums
from app.models.enums import (
    # Vendor enums
    VendorType,
    CooperationLevel,
    
    # Customer enums
    CustomerType,
    CustomerLevel,
    RiskLevel,
    
    # Sales enums
    OpportunityStage,
    
    # Order enums
    OrderType,
    OrderStatus,
    
    # Billing & Finance enums
    BillStatus,
    PaymentStatus,
    ReconciliationStatus,
    
    # Resource enums
    ResourceStatus,
    
    # Product enums
    ProductCategory,
    BillingUnit,
    
    # Policy enums
    PolicyType,
    ApprovalStatus,
)

# Vendor models
from app.models.vendor import (
    Vendor,
    ProductSKU,
    PricingPolicy,
)

# Customer models
from app.models.customer import (
    Customer,
    Contact,
    Opportunity,
)

# Order models
from app.models.order import (
    Order,
    OrderItem,
)

# Resource models
from app.models.resource import (
    Resource,
    ResourceTag,
)

# Billing models
from app.models.billing import (
    VendorBill,
    CustomerBill,
    Reconciliation,
)

# Finance models
from app.models.finance import (
    AccountReceivable,
    Payment,
    Invoice,
)

# Export all models and enums
__all__ = [
    # Base
    "BaseModel",
    
    # User
    "User",
    
    # Enums - Vendor
    "VendorType",
    "CooperationLevel",
    
    # Enums - Customer
    "CustomerType",
    "CustomerLevel",
    "RiskLevel",
    
    # Enums - Sales
    "OpportunityStage",
    
    # Enums - Order
    "OrderType",
    "OrderStatus",
    
    # Enums - Billing & Finance
    "BillStatus",
    "PaymentStatus",
    "ReconciliationStatus",
    
    # Enums - Resource
    "ResourceStatus",
    
    # Enums - Product
    "ProductCategory",
    "BillingUnit",
    
    # Enums - Policy
    "PolicyType",
    "ApprovalStatus",
    
    # Vendor models
    "Vendor",
    "ProductSKU",
    "PricingPolicy",
    
    # Customer models
    "Customer",
    "Contact",
    "Opportunity",
    
    # Order models
    "Order",
    "OrderItem",
    
    # Resource models
    "Resource",
    "ResourceTag",
    
    # Billing models
    "VendorBill",
    "CustomerBill",
    "Reconciliation",
    
    # Finance models
    "AccountReceivable",
    "Payment",
    "Invoice",
]
