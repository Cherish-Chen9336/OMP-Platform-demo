"""
Customer & CRM Models

This module contains models for customer management and CRM functionality.

Entities:
- Customer: Organizations or individuals who purchase cloud services
- Contact: Contact persons within customer organizations
- Opportunity: Sales opportunities and pipeline tracking
"""

from datetime import datetime, date
from decimal import Decimal
from typing import Optional
from sqlalchemy import (
    Column, String, Integer, Numeric, Boolean, DateTime, Text, Date,
    ForeignKey, Enum as SQLEnum, Index, CheckConstraint
)
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.models.base import BaseModel
from app.models.enums import (
    CustomerType, CustomerLevel, RiskLevel, OpportunityStage
)


class Customer(Base, BaseModel):
    """
    Customer organization or individual.
    
    Represents entities that purchase cloud services from us.
    Customers can be enterprises, SMBs, or individuals.
    
    Business Rules:
    - Each customer must have a unique code (e.g., CUST001)
    - Credit limit determines maximum outstanding balance
    - Risk level affects credit terms and approval workflows
    - Sales owner is responsible for the account
    - Account manager provides ongoing support (optional for smaller accounts)
    
    Relationships:
    - Has many Contacts (decision makers, technical contacts)
    - Has many Opportunities (sales pipeline)
    - Has many Orders (purchase history)
    - Has many CustomerBills (invoices)
    - Has many Payments (payment history)
    - Belongs to User (sales owner)
    """
    
    __tablename__ = "customers"
    
    # ========================================================================
    # BASIC INFORMATION
    # ========================================================================
    
    name = Column(
        String(255),
        nullable=False,
        index=True,
        comment="Customer organization or individual name"
    )
    
    code = Column(
        String(10),
        unique=True,
        nullable=False,
        index=True,
        comment="Unique customer code (e.g., 'CUST001')"
    )
    
    customer_type = Column(
        SQLEnum(CustomerType),
        nullable=False,
        index=True,
        comment="Customer type (Enterprise/SMB/Individual)"
    )
    
    # ========================================================================
    # BUSINESS INFORMATION
    # ========================================================================
    
    industry = Column(
        String(100),
        nullable=True,
        index=True,
        comment="Customer industry (Finance, Healthcare, E-commerce, etc.)"
    )
    
    region = Column(
        String(100),
        nullable=True,
        index=True,
        comment="Geographic region (North America, Asia Pacific, Europe, etc.)"
    )
    
    # ========================================================================
    # CUSTOMER TIER & RISK
    # ========================================================================
    
    customer_level = Column(
        SQLEnum(CustomerLevel),
        default=CustomerLevel.STANDARD,
        nullable=False,
        index=True,
        comment="Customer tier (Standard/VIP/Strategic)"
    )
    
    risk_level = Column(
        SQLEnum(RiskLevel),
        default=RiskLevel.MEDIUM,
        nullable=False,
        index=True,
        comment="Credit/payment risk level (Low/Medium/High)"
    )
    
    # ========================================================================
    # FINANCIAL TERMS
    # ========================================================================
    
    credit_limit = Column(
        Numeric(15, 2),
        nullable=True,
        comment="Maximum credit limit in USD"
    )
    
    payment_terms = Column(
        String(100),
        default="Net 30",
        nullable=False,
        comment="Payment terms (e.g., 'Net 30', 'Net 60', 'Prepaid')"
    )
    
    # ========================================================================
    # ACCOUNT OWNERSHIP
    # ========================================================================
    
    sales_owner_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
        comment="Sales representative responsible for this account"
    )
    
    account_manager_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        comment="Account manager for ongoing support (optional)"
    )
    
    # ========================================================================
    # STATUS
    # ========================================================================
    
    status = Column(
        String(20),
        default="active",
        nullable=False,
        index=True,
        comment="Customer status (active/inactive/suspended)"
    )
    
    # ========================================================================
    # RELATIONSHIPS
    # ========================================================================
    
    contacts = relationship(
        "Contact",
        back_populates="customer",
        lazy="select",
        cascade="all, delete-orphan"
    )
    
    opportunities = relationship(
        "Opportunity",
        back_populates="customer",
        lazy="select",
        cascade="all, delete-orphan"
    )
    
    orders = relationship(
        "Order",
        back_populates="customer",
        lazy="select"
    )
    
    bills = relationship(
        "CustomerBill",
        back_populates="customer",
        lazy="select"
    )
    
    payments = relationship(
        "Payment",
        back_populates="customer",
        lazy="select"
    )
    
    account_receivables = relationship(
        "AccountReceivable",
        back_populates="customer",
        lazy="select"
    )
    
    invoices = relationship(
        "Invoice",
        back_populates="customer",
        lazy="select"
    )
    
    resources = relationship(
        "Resource",
        back_populates="customer",
        lazy="select"
    )
    
    # ========================================================================
    # CONSTRAINTS & INDEXES
    # ========================================================================
    
    __table_args__ = (
        CheckConstraint("status IN ('active', 'inactive', 'suspended')", 
                       name="check_customer_status"),
        CheckConstraint("credit_limit IS NULL OR credit_limit >= 0", 
                       name="check_credit_limit"),
        Index("ix_customers_type_level", "customer_type", "customer_level"),
        Index("ix_customers_industry_region", "industry", "region"),
        {"comment": "Customer organizations and individuals"}
    )
    
    def __repr__(self) -> str:
        return f"<Customer(code={self.code}, name={self.name}, type={self.customer_type})>"
    
    def is_active(self) -> bool:
        """Check if customer is active and not soft deleted."""
        return self.status == "active" and not self.is_deleted
    
    def can_place_order(self, order_amount: Decimal) -> tuple[bool, Optional[str]]:
        """
        Check if customer can place an order.
        
        Args:
            order_amount: Proposed order amount
            
        Returns:
            Tuple of (can_place_order, reason_if_cannot)
        """
        if not self.is_active():
            return False, "Customer account is not active"
        
        if self.risk_level == RiskLevel.HIGH:
            return False, "Customer has high risk level - requires prepayment"
        
        # Check credit limit (simplified - would need to check outstanding balance)
        if self.credit_limit and order_amount > self.credit_limit:
            return False, f"Order amount exceeds credit limit of {self.credit_limit}"
        
        return True, None


class Contact(Base, BaseModel):
    """
    Contact person within a customer organization.
    
    Represents individuals we interact with at customer companies.
    Essential for communication and relationship management.
    
    Business Rules:
    - Each customer can have multiple contacts
    - One contact should be marked as primary
    - Email should be unique per customer (same person can't have duplicate entries)
    
    Contact Types (stored in position field):
    - Decision Maker: Final approval authority
    - Technical Lead: Technical requirements and implementation
    - Finance/Procurement: Contract and payment handling
    """
    
    __tablename__ = "contacts"
    
    # ========================================================================
    # RELATIONSHIPS
    # ========================================================================
    
    customer_id = Column(
        Integer,
        ForeignKey("customers.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Customer this contact belongs to"
    )
    
    # ========================================================================
    # CONTACT INFORMATION
    # ========================================================================
    
    name = Column(
        String(100),
        nullable=False,
        comment="Contact person's full name"
    )
    
    email = Column(
        String(255),
        nullable=False,
        index=True,
        comment="Contact email address"
    )
    
    phone = Column(
        String(50),
        nullable=True,
        comment="Contact phone number"
    )
    
    position = Column(
        String(100),
        nullable=True,
        comment="Job title or position (e.g., 'CTO', 'Procurement Manager')"
    )
    
    # ========================================================================
    # PRIMARY CONTACT FLAG
    # ========================================================================
    
    is_primary = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="Whether this is the primary contact for the customer"
    )
    
    # ========================================================================
    # RELATIONSHIPS
    # ========================================================================
    
    customer = relationship(
        "Customer",
        back_populates="contacts",
        lazy="select"
    )
    
    # ========================================================================
    # CONSTRAINTS & INDEXES
    # ========================================================================
    
    __table_args__ = (
        Index("ix_contacts_customer_email", "customer_id", "email", unique=True),
        Index("ix_contacts_customer_primary", "customer_id", "is_primary"),
        {"comment": "Contact persons within customer organizations"}
    )
    
    def __repr__(self) -> str:
        return f"<Contact(name={self.name}, email={self.email}, customer_id={self.customer_id})>"


class Opportunity(Base, BaseModel):
    """
    Sales opportunity in the pipeline.
    
    Represents potential deals being pursued with customers.
    Tracks progress through sales stages and expected revenue.
    
    Sales Pipeline Stages:
    1. Lead: Initial contact, needs qualification
    2. Proposal: Technical solution proposed
    3. Quote: Pricing provided
    4. Negotiation: Terms being discussed
    5. Won: Deal closed successfully
    6. Lost: Deal lost or abandoned
    
    Business Rules:
    - Opportunity code is auto-generated (e.g., OPP20260203001)
    - Probability indicates likelihood of closing (0-100%)
    - When won, should create an Order
    - When lost, should capture lost_reason for analysis
    """
    
    __tablename__ = "opportunities"
    
    # ========================================================================
    # RELATIONSHIPS
    # ========================================================================
    
    customer_id = Column(
        Integer,
        ForeignKey("customers.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Customer this opportunity is for"
    )
    
    sales_owner_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
        comment="Sales rep responsible for this opportunity"
    )
    
    # ========================================================================
    # OPPORTUNITY DETAILS
    # ========================================================================
    
    opportunity_name = Column(
        String(255),
        nullable=False,
        comment="Descriptive name of the opportunity"
    )
    
    opportunity_code = Column(
        String(20),
        unique=True,
        nullable=False,
        index=True,
        comment="Auto-generated unique code (e.g., 'OPP20260203001')"
    )
    
    # ========================================================================
    # SALES STAGE
    # ========================================================================
    
    stage = Column(
        SQLEnum(OpportunityStage),
        default=OpportunityStage.LEAD,
        nullable=False,
        index=True,
        comment="Current sales pipeline stage"
    )
    
    probability = Column(
        Integer,
        default=0,
        nullable=False,
        comment="Probability of closing (0-100%)"
    )
    
    # ========================================================================
    # FINANCIAL ESTIMATES
    # ========================================================================
    
    estimated_amount = Column(
        Numeric(15, 2),
        nullable=False,
        comment="Estimated deal value (revenue)"
    )
    
    estimated_margin = Column(
        Numeric(15, 2),
        nullable=True,
        comment="Estimated profit margin"
    )
    
    # ========================================================================
    # TIMELINE
    # ========================================================================
    
    expected_close_date = Column(
        Date,
        nullable=True,
        index=True,
        comment="Expected date to close the deal"
    )
    
    closed_at = Column(
        DateTime,
        nullable=True,
        comment="Actual date when opportunity was won or lost"
    )
    
    # ========================================================================
    # STATUS & OUTCOME
    # ========================================================================
    
    status = Column(
        String(20),
        default="Open",
        nullable=False,
        index=True,
        comment="Opportunity status (Open/Won/Lost)"
    )
    
    lost_reason = Column(
        Text,
        nullable=True,
        comment="Reason why opportunity was lost (for analysis)"
    )
    
    # ========================================================================
    # RELATIONSHIPS
    # ========================================================================
    
    customer = relationship(
        "Customer",
        back_populates="opportunities",
        lazy="select"
    )
    
    orders = relationship(
        "Order",
        back_populates="opportunity",
        lazy="select"
    )
    
    # ========================================================================
    # CONSTRAINTS & INDEXES
    # ========================================================================
    
    __table_args__ = (
        CheckConstraint("status IN ('Open', 'Won', 'Lost')", 
                       name="check_opportunity_status"),
        CheckConstraint("probability >= 0 AND probability <= 100", 
                       name="check_probability_range"),
        CheckConstraint("estimated_amount >= 0", 
                       name="check_estimated_amount"),
        Index("ix_opportunities_customer_stage", "customer_id", "stage"),
        Index("ix_opportunities_owner_status", "sales_owner_id", "status"),
        Index("ix_opportunities_close_date", "expected_close_date"),
        {"comment": "Sales opportunities and pipeline tracking"}
    )
    
    def __repr__(self) -> str:
        return f"<Opportunity(code={self.opportunity_code}, name={self.opportunity_name}, stage={self.stage})>"
    
    def is_open(self) -> bool:
        """Check if opportunity is still open (not won or lost)."""
        return self.status == "Open" and not self.is_deleted
    
    def mark_as_won(self, closed_by: Optional[int] = None) -> None:
        """
        Mark opportunity as won.
        
        Args:
            closed_by: User ID who closed the opportunity
        """
        self.status = "Won"
        self.stage = OpportunityStage.WON
        self.probability = 100
        self.closed_at = datetime.utcnow()
        if closed_by:
            self.updated_by = closed_by
    
    def mark_as_lost(self, reason: str, closed_by: Optional[int] = None) -> None:
        """
        Mark opportunity as lost.
        
        Args:
            reason: Why the opportunity was lost
            closed_by: User ID who closed the opportunity
        """
        self.status = "Lost"
        self.stage = OpportunityStage.LOST
        self.probability = 0
        self.lost_reason = reason
        self.closed_at = datetime.utcnow()
        if closed_by:
            self.updated_by = closed_by
    
    def is_overdue(self) -> bool:
        """Check if expected close date has passed for an open opportunity."""
        if not self.is_open() or not self.expected_close_date:
            return False
        return date.today() > self.expected_close_date
