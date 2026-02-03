"""
Vendor Management Models

This module contains models for managing cloud vendors, their products,
and pricing policies.

Entities:
- Vendor: Cloud service providers (AWS, GCP, Azure, etc.)
- ProductSKU: Vendor's product/service catalog with base pricing
- PricingPolicy: Special discounts, rebates, and pricing rules
"""

from datetime import datetime, date
from decimal import Decimal
from typing import Optional
from sqlalchemy import (
    Column, String, Integer, Numeric, Boolean, DateTime, Text, Date,
    ForeignKey, Enum as SQLEnum, UniqueConstraint, Index, CheckConstraint
)
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.models.base import BaseModel
from app.models.enums import (
    VendorType, CooperationLevel, ProductCategory, 
    BillingUnit, PolicyType, ApprovalStatus
)


class Vendor(Base, BaseModel):
    """
    Cloud vendor (e.g., AWS, GCP, Azure, Alibaba Cloud).
    
    Represents a cloud service provider that we partner with to resell
    their services to our customers.
    
    Business Rules:
    - Each vendor must have a unique 6-character code (e.g., AWS001, GCP001)
    - Vendors can have API integration for automated resource management
    - Contract dates track partnership agreements
    - Settlement currency determines billing and reconciliation
    
    Relationships:
    - Has many ProductSKUs (their service catalog)
    - Has many PricingPolicies (special pricing agreements)
    - Has many VendorBills (cost invoices from vendor)
    - Has many Resources (customer resources hosted on this vendor)
    """
    
    __tablename__ = "vendors"
    
    # ========================================================================
    # BASIC INFORMATION
    # ========================================================================
    
    name = Column(
        String(100),
        nullable=False,
        index=True,
        comment="Vendor name (e.g., 'Amazon Web Services')"
    )
    
    code = Column(
        String(6),
        unique=True,
        nullable=False,
        index=True,
        comment="Unique vendor code (e.g., 'AWS001')"
    )
    
    vendor_type = Column(
        SQLEnum(VendorType),
        nullable=False,
        index=True,
        comment="Type of cloud service (IaaS, PaaS, SaaS)"
    )
    
    cooperation_level = Column(
        SQLEnum(CooperationLevel),
        nullable=False,
        default=CooperationLevel.SILVER,
        comment="Partnership tier (Silver/Gold/Platinum)"
    )
    
    # ========================================================================
    # CONTACT INFORMATION
    # ========================================================================
    
    contact_name = Column(
        String(100),
        nullable=True,
        comment="Primary contact person name"
    )
    
    contact_email = Column(
        String(255),
        nullable=False,
        comment="Primary contact email"
    )
    
    contact_phone = Column(
        String(50),
        nullable=True,
        comment="Primary contact phone number"
    )
    
    # ========================================================================
    # API INTEGRATION
    # ========================================================================
    
    api_enabled = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="Whether API integration is enabled"
    )
    
    api_base_url = Column(
        String(255),
        nullable=True,
        comment="Vendor API base URL for integration"
    )
    
    api_key_encrypted = Column(
        Text,
        nullable=True,
        comment="Encrypted API key/credentials (use app.core.security for encryption)"
    )
    
    # ========================================================================
    # FINANCIAL TERMS
    # ========================================================================
    
    settlement_currency = Column(
        String(3),
        default="USD",
        nullable=False,
        comment="Currency for vendor settlements (ISO 4217 code)"
    )
    
    payment_terms = Column(
        String(100),
        nullable=True,
        comment="Payment terms (e.g., 'Net 30', 'Net 60')"
    )
    
    # ========================================================================
    # CONTRACT INFORMATION
    # ========================================================================
    
    contract_start_date = Column(
        Date,
        nullable=True,
        comment="Partnership contract start date"
    )
    
    contract_end_date = Column(
        Date,
        nullable=True,
        comment="Partnership contract end date"
    )
    
    # ========================================================================
    # STATUS
    # ========================================================================
    
    status = Column(
        String(20),
        default="active",
        nullable=False,
        index=True,
        comment="Vendor status (active/inactive)"
    )
    
    # ========================================================================
    # RELATIONSHIPS
    # ========================================================================
    
    product_skus = relationship(
        "ProductSKU",
        back_populates="vendor",
        lazy="select",
        cascade="all, delete-orphan"
    )
    
    pricing_policies = relationship(
        "PricingPolicy",
        back_populates="vendor",
        lazy="select",
        cascade="all, delete-orphan"
    )
    
    vendor_bills = relationship(
        "VendorBill",
        back_populates="vendor",
        lazy="select"
    )
    
    resources = relationship(
        "Resource",
        back_populates="vendor",
        lazy="select"
    )
    
    # ========================================================================
    # CONSTRAINTS & INDEXES
    # ========================================================================
    
    __table_args__ = (
        CheckConstraint("status IN ('active', 'inactive')", name="check_vendor_status"),
        CheckConstraint("LENGTH(code) = 6", name="check_vendor_code_length"),
        Index("ix_vendors_type_status", "vendor_type", "status"),
        {"comment": "Cloud vendors we partner with for reselling services"}
    )
    
    def __repr__(self) -> str:
        return f"<Vendor(code={self.code}, name={self.name}, type={self.vendor_type})>"
    
    def is_active(self) -> bool:
        """Check if vendor is active and not soft deleted."""
        return self.status == "active" and not self.is_deleted
    
    def is_contract_valid(self) -> bool:
        """Check if vendor contract is currently valid."""
        if not self.contract_start_date or not self.contract_end_date:
            return False
        today = date.today()
        return self.contract_start_date <= today <= self.contract_end_date


class ProductSKU(Base, BaseModel):
    """
    Product/Service SKU from a vendor.
    
    Represents individual products or services that vendors offer
    (e.g., AWS EC2 t3.medium, GCP Cloud Storage Standard).
    
    Business Rules:
    - Each vendor can have multiple SKUs
    - SKU code must be unique per vendor
    - Base price is vendor's list price (before discounts)
    - SKUs can have effective and expiry dates for pricing changes
    
    Relationships:
    - Belongs to one Vendor
    - Has many OrderItems (when customers purchase)
    """
    
    __tablename__ = "product_skus"
    
    # ========================================================================
    # RELATIONSHIPS
    # ========================================================================
    
    vendor_id = Column(
        Integer,
        ForeignKey("vendors.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Vendor this SKU belongs to"
    )
    
    # ========================================================================
    # PRODUCT INFORMATION
    # ========================================================================
    
    sku_code = Column(
        String(100),
        nullable=False,
        comment="Vendor's SKU identifier (e.g., 't3.medium', 'standard-storage')"
    )
    
    product_name = Column(
        String(255),
        nullable=False,
        index=True,
        comment="Human-readable product name"
    )
    
    category = Column(
        SQLEnum(ProductCategory),
        nullable=False,
        index=True,
        comment="Product category (Compute, Storage, Network, etc.)"
    )
    
    description = Column(
        Text,
        nullable=True,
        comment="Detailed product description and specifications"
    )
    
    # ========================================================================
    # PRICING
    # ========================================================================
    
    billing_unit = Column(
        SQLEnum(BillingUnit),
        nullable=False,
        comment="Unit of measurement for billing (Hour, Month, GB, etc.)"
    )
    
    base_price = Column(
        Numeric(15, 4),
        nullable=False,
        comment="Vendor's base/list price per unit"
    )
    
    currency = Column(
        String(3),
        default="USD",
        nullable=False,
        comment="Currency for pricing (ISO 4217 code)"
    )
    
    # ========================================================================
    # VALIDITY
    # ========================================================================
    
    is_active = Column(
        Boolean,
        default=True,
        nullable=False,
        index=True,
        comment="Whether this SKU is currently available for sale"
    )
    
    effective_date = Column(
        Date,
        nullable=True,
        comment="Date this pricing becomes effective"
    )
    
    expiry_date = Column(
        Date,
        nullable=True,
        comment="Date this pricing expires"
    )
    
    # ========================================================================
    # RELATIONSHIPS
    # ========================================================================
    
    vendor = relationship(
        "Vendor",
        back_populates="product_skus",
        lazy="select"
    )
    
    order_items = relationship(
        "OrderItem",
        back_populates="product_sku",
        lazy="select"
    )
    
    # ========================================================================
    # CONSTRAINTS & INDEXES
    # ========================================================================
    
    __table_args__ = (
        UniqueConstraint("vendor_id", "sku_code", name="uq_vendor_sku"),
        CheckConstraint("base_price >= 0", name="check_sku_base_price"),
        Index("ix_product_skus_category_active", "category", "is_active"),
        Index("ix_product_skus_vendor_category", "vendor_id", "category"),
        {"comment": "Vendor product catalog with pricing"}
    )
    
    def __repr__(self) -> str:
        return f"<ProductSKU(vendor_id={self.vendor_id}, sku={self.sku_code}, name={self.product_name})>"
    
    def is_currently_active(self) -> bool:
        """Check if SKU is active and within valid date range."""
        if not self.is_active or self.is_deleted:
            return False
        
        today = date.today()
        
        # Check effective date
        if self.effective_date and today < self.effective_date:
            return False
        
        # Check expiry date
        if self.expiry_date and today > self.expiry_date:
            return False
        
        return True
    
    def get_effective_price(self, quantity: Decimal = Decimal("1")) -> Decimal:
        """
        Get effective price (placeholder for future discount logic).
        
        Args:
            quantity: Quantity being purchased (for volume discounts)
            
        Returns:
            Effective price per unit
        """
        # TODO: Apply pricing policies, volume discounts, etc.
        return self.base_price


class PricingPolicy(Base, BaseModel):
    """
    Pricing policy for special discounts, rebates, and pricing rules.
    
    Represents negotiated pricing agreements with vendors or special
    pricing we offer to customers based on various conditions.
    
    Types:
    - Discount: Direct price reduction applied at order time
    - Rebate: Cash back paid after billing period
    - Special Price: Override base price with fixed price
    
    Target Types:
    - CustomerLevel: Apply to all VIP/Strategic customers
    - Region: Apply to specific geographic regions
    - Industry: Apply to customers in specific industries
    - Customer: Apply to specific customer (use target_value = customer_id)
    
    Business Rules:
    - Policies require approval before activation
    - Policies have effective and expiry dates
    - Min_amount sets threshold for policy to apply
    - Either discount_rate OR rebate_rate should be set (not both)
    """
    
    __tablename__ = "pricing_policies"
    
    # ========================================================================
    # RELATIONSHIPS
    # ========================================================================
    
    vendor_id = Column(
        Integer,
        ForeignKey("vendors.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Vendor this policy applies to"
    )
    
    # ========================================================================
    # POLICY DEFINITION
    # ========================================================================
    
    policy_name = Column(
        String(255),
        nullable=False,
        comment="Policy name (e.g., 'Q1 2026 VIP Discount')"
    )
    
    policy_type = Column(
        SQLEnum(PolicyType),
        nullable=False,
        comment="Type of policy (Discount/Rebate/SpecialPrice)"
    )
    
    # ========================================================================
    # TARGET CONDITIONS
    # ========================================================================
    
    target_type = Column(
        String(50),
        nullable=False,
        comment="What this policy targets (CustomerLevel, Region, Industry, Customer)"
    )
    
    target_value = Column(
        String(100),
        nullable=False,
        comment="Specific target value (e.g., 'VIP', 'Finance', 'CUST001')"
    )
    
    # ========================================================================
    # PRICING ADJUSTMENTS
    # ========================================================================
    
    discount_rate = Column(
        Numeric(5, 4),
        nullable=True,
        comment="Discount percentage as decimal (e.g., 0.1000 for 10%)"
    )
    
    rebate_rate = Column(
        Numeric(5, 4),
        nullable=True,
        comment="Rebate percentage as decimal (e.g., 0.0500 for 5%)"
    )
    
    min_amount = Column(
        Numeric(15, 2),
        nullable=True,
        comment="Minimum order amount for policy to apply"
    )
    
    # ========================================================================
    # VALIDITY
    # ========================================================================
    
    effective_date = Column(
        Date,
        nullable=False,
        index=True,
        comment="Date this policy becomes effective"
    )
    
    expiry_date = Column(
        Date,
        nullable=True,
        comment="Date this policy expires"
    )
    
    approval_status = Column(
        SQLEnum(ApprovalStatus),
        default=ApprovalStatus.DRAFT,
        nullable=False,
        index=True,
        comment="Approval workflow status"
    )
    
    approved_by = Column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        comment="User who approved this policy"
    )
    
    approved_at = Column(
        DateTime,
        nullable=True,
        comment="When policy was approved"
    )
    
    # ========================================================================
    # RELATIONSHIPS
    # ========================================================================
    
    vendor = relationship(
        "Vendor",
        back_populates="pricing_policies",
        lazy="select"
    )
    
    # ========================================================================
    # CONSTRAINTS & INDEXES
    # ========================================================================
    
    __table_args__ = (
        CheckConstraint("discount_rate IS NULL OR (discount_rate >= 0 AND discount_rate <= 1)", 
                       name="check_discount_rate_range"),
        CheckConstraint("rebate_rate IS NULL OR (rebate_rate >= 0 AND rebate_rate <= 1)", 
                       name="check_rebate_rate_range"),
        CheckConstraint("min_amount IS NULL OR min_amount >= 0", 
                       name="check_min_amount"),
        Index("ix_pricing_policies_vendor_status", "vendor_id", "approval_status"),
        Index("ix_pricing_policies_dates", "effective_date", "expiry_date"),
        Index("ix_pricing_policies_target", "target_type", "target_value"),
        {"comment": "Pricing policies for discounts, rebates, and special pricing"}
    )
    
    def __repr__(self) -> str:
        return f"<PricingPolicy(id={self.id}, name={self.policy_name}, type={self.policy_type})>"
    
    def is_currently_effective(self) -> bool:
        """Check if policy is approved and within valid date range."""
        if self.approval_status != ApprovalStatus.APPROVED or self.is_deleted:
            return False
        
        today = date.today()
        
        # Must be past effective date
        if today < self.effective_date:
            return False
        
        # Must not be past expiry date (if set)
        if self.expiry_date and today > self.expiry_date:
            return False
        
        return True
    
    def applies_to_order(self, customer_level: str = None, region: str = None, 
                        industry: str = None, customer_code: str = None,
                        order_amount: Decimal = None) -> bool:
        """
        Check if this policy applies to a specific order.
        
        Args:
            customer_level: Customer tier (VIP, Strategic, etc.)
            region: Customer region
            industry: Customer industry
            customer_code: Specific customer code
            order_amount: Total order amount
            
        Returns:
            True if policy applies to this order
        """
        if not self.is_currently_effective():
            return False
        
        # Check minimum amount threshold
        if self.min_amount and order_amount and order_amount < self.min_amount:
            return False
        
        # Check target match
        if self.target_type == "CustomerLevel" and customer_level == self.target_value:
            return True
        elif self.target_type == "Region" and region == self.target_value:
            return True
        elif self.target_type == "Industry" and industry == self.target_value:
            return True
        elif self.target_type == "Customer" and customer_code == self.target_value:
            return True
        
        return False
    
    def calculate_adjustment(self, base_amount: Decimal) -> Decimal:
        """
        Calculate price adjustment based on policy type.
        
        Args:
            base_amount: Original amount before adjustment
            
        Returns:
            Adjusted amount (for discount) or rebate amount (for rebate)
        """
        if self.policy_type == PolicyType.DISCOUNT and self.discount_rate:
            # Return discounted price
            return base_amount * (Decimal("1") - self.discount_rate)
        elif self.policy_type == PolicyType.REBATE and self.rebate_rate:
            # Return rebate amount
            return base_amount * self.rebate_rate
        
        return base_amount
