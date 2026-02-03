"""
Billing & Reconciliation Models

This module contains models for managing billing and cost reconciliation.

Entities:
- VendorBill: Bills/invoices from cloud vendors (our costs)
- CustomerBill: Bills/invoices to our customers (our revenue)
- Reconciliation: Cost reconciliation records (comparing expected vs. actual)
"""

from datetime import datetime
from decimal import Decimal
from typing import Optional
from sqlalchemy import (
    Column, String, Integer, Numeric, DateTime, Text,
    ForeignKey, Enum as SQLEnum, Index, CheckConstraint, UniqueConstraint
)
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.models.base import BaseModel
from app.models.enums import BillStatus, ReconciliationStatus


class VendorBill(Base, BaseModel):
    """
    Bill/invoice from a cloud vendor.
    
    Represents costs charged to us by vendors (AWS, GCP, Azure, etc.).
    Essential for:
    - Cost tracking and analysis
    - Profit margin calculation
    - Vendor payment processing
    - Cost reconciliation with customer billing
    
    Business Rules:
    - Bills are typically imported monthly from vendor APIs or billing portals
    - Each bill record represents a line item (not entire invoice)
    - Bill_month format: "YYYY-MM" (e.g., "2026-02")
    - Resource_id links to our resource inventory (if identifiable)
    - Billing_item contains description of the charge
    - Usage_quantity tracks consumption (e.g., hours, GB, requests)
    
    Import Process:
    1. Fetch billing data from vendor API (monthly)
    2. Parse and normalize data
    3. Link to resources (if possible)
    4. Import to VendorBill table
    5. Use for reconciliation with customer bills
    
    Example:
    - Vendor: AWS
    - Bill Month: 2026-02
    - Resource: i-0abc123 (EC2 instance)
    - Amount: $432.50
    - Billing Item: "EC2 Instance t3.medium usage"
    - Usage Quantity: 720 (hours)
    """
    
    __tablename__ = "vendor_bills"
    
    # ========================================================================
    # VENDOR RELATIONSHIP
    # ========================================================================
    
    vendor_id = Column(
        Integer,
        ForeignKey("vendors.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
        comment="Vendor who sent this bill"
    )
    
    # ========================================================================
    # BILLING PERIOD
    # ========================================================================
    
    bill_month = Column(
        String(7),  # YYYY-MM format
        nullable=False,
        index=True,
        comment="Billing month (format: YYYY-MM, e.g., '2026-02')"
    )
    
    # ========================================================================
    # RESOURCE IDENTIFICATION
    # ========================================================================
    
    vendor_account_id = Column(
        String(100),
        nullable=False,
        index=True,
        comment="Vendor account ID where charge occurred"
    )
    
    resource_id = Column(
        Integer,
        ForeignKey("resources.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="Linked resource in our inventory (if identifiable)"
    )
    
    # ========================================================================
    # CHARGE DETAILS
    # ========================================================================
    
    amount = Column(
        Numeric(15, 2),
        nullable=False,
        comment="Charge amount"
    )
    
    currency = Column(
        String(3),
        default="USD",
        nullable=False,
        comment="Currency (ISO 4217 code)"
    )
    
    billing_item = Column(
        Text,
        nullable=False,
        comment="Description of the charge (service, usage type, etc.)"
    )
    
    usage_quantity = Column(
        Numeric(15, 4),
        nullable=True,
        comment="Usage quantity (hours, GB, requests, etc.)"
    )
    
    usage_unit = Column(
        String(50),
        nullable=True,
        comment="Unit of usage (Hour, GB, Request, etc.)"
    )
    
    # ========================================================================
    # METADATA
    # ========================================================================
    
    vendor_bill_id = Column(
        String(255),
        nullable=True,
        comment="Vendor's internal bill/charge ID (for reference)"
    )
    
    imported_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
        comment="When this bill data was imported into our system"
    )
    
    # ========================================================================
    # RELATIONSHIPS
    # ========================================================================
    
    vendor = relationship(
        "Vendor",
        back_populates="vendor_bills",
        lazy="select"
    )
    
    resource = relationship(
        "Resource",
        back_populates="vendor_bills",
        lazy="select"
    )
    
    # ========================================================================
    # CONSTRAINTS & INDEXES
    # ========================================================================
    
    __table_args__ = (
        CheckConstraint("amount >= 0", name="check_vendor_bill_amount"),
        CheckConstraint("bill_month ~ '^[0-9]{4}-[0-9]{2}$'", 
                       name="check_bill_month_format"),
        Index("ix_vendor_bills_vendor_month", "vendor_id", "bill_month"),
        Index("ix_vendor_bills_account_month", "vendor_account_id", "bill_month"),
        Index("ix_vendor_bills_resource", "resource_id"),
        {"comment": "Bills and charges from cloud vendors"}
    )
    
    def __repr__(self) -> str:
        return f"<VendorBill(vendor_id={self.vendor_id}, month={self.bill_month}, amount={self.amount})>"


class CustomerBill(Base, BaseModel):
    """
    Bill/invoice to a customer.
    
    Represents revenue we generate by billing customers for cloud services.
    Essential for:
    - Revenue tracking
    - Customer payment collection
    - Financial reporting
    - AR (Accounts Receivable) management
    
    Business Rules:
    - Bills are generated monthly (or per billing cycle)
    - Bill number is auto-generated and unique (e.g., BILL20260203001)
    - Each bill may cover multiple orders or usage periods
    - Status workflow: Draft → Confirmed → Sent → Paid
    - Confirmed_at marks when bill was finalized
    - Bills can be linked to orders for traceability
    
    Bill Generation Process:
    1. Aggregate usage/charges for billing period
    2. Create draft bills
    3. Review and confirm
    4. Send to customers
    5. Track payment status
    
    Example:
    - Customer: CUST001
    - Bill Month: 2026-02
    - Total Amount: $5,432.50
    - Status: Sent
    - Covers: Order ORD20260101001 (monthly billing)
    """
    
    __tablename__ = "customer_bills"
    
    # ========================================================================
    # CUSTOMER & ORDER RELATIONSHIPS
    # ========================================================================
    
    customer_id = Column(
        Integer,
        ForeignKey("customers.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
        comment="Customer being billed"
    )
    
    order_id = Column(
        Integer,
        ForeignKey("orders.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="Related order (if bill is for a specific order)"
    )
    
    # ========================================================================
    # BILL IDENTIFICATION
    # ========================================================================
    
    bill_number = Column(
        String(20),
        unique=True,
        nullable=False,
        index=True,
        comment="Auto-generated unique bill number (e.g., 'BILL20260203001')"
    )
    
    bill_month = Column(
        String(7),  # YYYY-MM format
        nullable=False,
        index=True,
        comment="Billing month (format: YYYY-MM)"
    )
    
    # ========================================================================
    # AMOUNT
    # ========================================================================
    
    total_amount = Column(
        Numeric(15, 2),
        nullable=False,
        comment="Total bill amount"
    )
    
    currency = Column(
        String(3),
        default="USD",
        nullable=False,
        comment="Currency (ISO 4217 code)"
    )
    
    # ========================================================================
    # STATUS & TRACKING
    # ========================================================================
    
    status = Column(
        SQLEnum(BillStatus),
        default=BillStatus.DRAFT,
        nullable=False,
        index=True,
        comment="Bill status (Draft/Confirmed/Sent/Paid)"
    )
    
    confirmed_at = Column(
        DateTime,
        nullable=True,
        comment="When bill was confirmed/finalized"
    )
    
    sent_at = Column(
        DateTime,
        nullable=True,
        comment="When bill was sent to customer"
    )
    
    due_date = Column(
        DateTime,
        nullable=True,
        index=True,
        comment="Payment due date"
    )
    
    paid_at = Column(
        DateTime,
        nullable=True,
        comment="When bill was fully paid"
    )
    
    # ========================================================================
    # RELATIONSHIPS
    # ========================================================================
    
    customer = relationship(
        "Customer",
        back_populates="bills",
        lazy="select"
    )
    
    order = relationship(
        "Order",
        back_populates="bills",
        lazy="select"
    )
    
    payments = relationship(
        "Payment",
        back_populates="customer_bill",
        lazy="select"
    )
    
    # ========================================================================
    # CONSTRAINTS & INDEXES
    # ========================================================================
    
    __table_args__ = (
        CheckConstraint("total_amount >= 0", name="check_customer_bill_amount"),
        CheckConstraint("bill_month ~ '^[0-9]{4}-[0-9]{2}$'", 
                       name="check_customer_bill_month_format"),
        Index("ix_customer_bills_customer_month", "customer_id", "bill_month"),
        Index("ix_customer_bills_status", "status"),
        {"comment": "Bills and invoices to customers"}
    )
    
    def __repr__(self) -> str:
        return f"<CustomerBill(number={self.bill_number}, customer_id={self.customer_id}, amount={self.total_amount})>"
    
    def confirm(self, confirmed_by: Optional[int] = None) -> None:
        """
        Confirm the bill (finalize for sending).
        
        Args:
            confirmed_by: User ID who confirmed the bill
        """
        if self.status != BillStatus.DRAFT:
            raise ValueError(f"Cannot confirm bill in {self.status} status")
        
        self.status = BillStatus.CONFIRMED
        self.confirmed_at = datetime.utcnow()
        if confirmed_by:
            self.updated_by = confirmed_by
    
    def mark_as_sent(self, sent_by: Optional[int] = None) -> None:
        """
        Mark bill as sent to customer.
        
        Args:
            sent_by: User ID who sent the bill
        """
        if self.status not in [BillStatus.CONFIRMED, BillStatus.SENT]:
            raise ValueError(f"Cannot send bill in {self.status} status")
        
        self.status = BillStatus.SENT
        self.sent_at = datetime.utcnow()
        if sent_by:
            self.updated_by = sent_by
    
    def mark_as_paid(self, paid_by: Optional[int] = None) -> None:
        """
        Mark bill as fully paid.
        
        Args:
            paid_by: User ID who recorded the payment
        """
        self.status = BillStatus.PAID
        self.paid_at = datetime.utcnow()
        if paid_by:
            self.updated_by = paid_by


class Reconciliation(Base, BaseModel):
    """
    Cost reconciliation record.
    
    Compares expected costs (from orders) with actual costs (from vendor bills).
    Essential for:
    - Identifying billing discrepancies
    - Cost control and optimization
    - Vendor bill validation
    - Profit margin verification
    
    Business Rules:
    - Reconciliation is typically performed monthly
    - Can be at customer level or vendor level
    - Expected amount comes from order pricing
    - Actual amount comes from vendor bills
    - Difference = Actual - Expected (positive means overcharge)
    - Status workflow: Pending → Matched/Mismatch → Resolved
    - Large differences require investigation
    
    Reconciliation Process:
    1. Import vendor bills for the month
    2. Calculate expected costs from active orders
    3. Compare actual vs. expected
    4. Flag mismatches (typically >5% difference)
    5. Investigate root causes
    6. Resolve (adjust billing, contact vendor, update pricing)
    
    Common Mismatch Reasons:
    - Usage spike (customer used more than estimated)
    - Pricing changes not reflected in our system
    - Hidden charges (data transfer, support fees)
    - Vendor billing errors
    - Resource tagging issues
    
    Example:
    - Bill Month: 2026-02
    - Customer: CUST001
    - Vendor: AWS
    - Expected: $5,000 (from order pricing)
    - Actual: $5,432 (from vendor bills)
    - Difference: +$432 (8.6% overage)
    - Status: Mismatch → Investigate
    """
    
    __tablename__ = "reconciliations"
    
    # ========================================================================
    # BILLING PERIOD
    # ========================================================================
    
    bill_month = Column(
        String(7),  # YYYY-MM format
        nullable=False,
        index=True,
        comment="Billing month being reconciled (format: YYYY-MM)"
    )
    
    # ========================================================================
    # RELATIONSHIPS (OPTIONAL - CAN BE CUSTOMER OR VENDOR LEVEL)
    # ========================================================================
    
    customer_id = Column(
        Integer,
        ForeignKey("customers.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="Customer being reconciled (if customer-level reconciliation)"
    )
    
    vendor_id = Column(
        Integer,
        ForeignKey("vendors.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="Vendor being reconciled (if vendor-level reconciliation)"
    )
    
    # ========================================================================
    # AMOUNTS
    # ========================================================================
    
    expected_amount = Column(
        Numeric(15, 2),
        nullable=False,
        comment="Expected cost from orders/pricing"
    )
    
    actual_amount = Column(
        Numeric(15, 2),
        nullable=False,
        comment="Actual cost from vendor bills"
    )
    
    difference = Column(
        Numeric(15, 2),
        nullable=False,
        comment="Difference (actual - expected); positive = overcharge"
    )
    
    difference_percentage = Column(
        Numeric(5, 2),
        nullable=True,
        comment="Percentage difference ((difference / expected) * 100)"
    )
    
    currency = Column(
        String(3),
        default="USD",
        nullable=False,
        comment="Currency (ISO 4217 code)"
    )
    
    # ========================================================================
    # STATUS & RESOLUTION
    # ========================================================================
    
    status = Column(
        SQLEnum(ReconciliationStatus),
        default=ReconciliationStatus.PENDING,
        nullable=False,
        index=True,
        comment="Reconciliation status"
    )
    
    notes = Column(
        Text,
        nullable=True,
        comment="Investigation notes and resolution details"
    )
    
    resolved_by = Column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        comment="User who resolved the reconciliation"
    )
    
    resolved_at = Column(
        DateTime,
        nullable=True,
        comment="When reconciliation was resolved"
    )
    
    # ========================================================================
    # RELATIONSHIPS
    # ========================================================================
    
    customer = relationship(
        "Customer",
        lazy="select"
    )
    
    vendor = relationship(
        "Vendor",
        lazy="select"
    )
    
    # ========================================================================
    # CONSTRAINTS & INDEXES
    # ========================================================================
    
    __table_args__ = (
        CheckConstraint("bill_month ~ '^[0-9]{4}-[0-9]{2}$'", 
                       name="check_reconciliation_month_format"),
        Index("ix_reconciliations_month_status", "bill_month", "status"),
        Index("ix_reconciliations_customer_month", "customer_id", "bill_month"),
        Index("ix_reconciliations_vendor_month", "vendor_id", "bill_month"),
        {"comment": "Cost reconciliation records (expected vs. actual)"}
    )
    
    def __repr__(self) -> str:
        return f"<Reconciliation(month={self.bill_month}, expected={self.expected_amount}, actual={self.actual_amount}, diff={self.difference})>"
    
    def calculate_difference(self) -> None:
        """Calculate difference and percentage."""
        self.difference = self.actual_amount - self.expected_amount
        
        if self.expected_amount > 0:
            self.difference_percentage = (self.difference / self.expected_amount) * Decimal("100")
        else:
            self.difference_percentage = None
    
    def auto_determine_status(self, threshold_percentage: Decimal = Decimal("5.0")) -> None:
        """
        Automatically determine status based on difference.
        
        Args:
            threshold_percentage: Threshold for considering as mismatch (default 5%)
        """
        if self.difference_percentage is None:
            self.calculate_difference()
        
        if self.difference_percentage is not None:
            abs_diff_pct = abs(self.difference_percentage)
            if abs_diff_pct <= threshold_percentage:
                self.status = ReconciliationStatus.MATCHED
            else:
                self.status = ReconciliationStatus.MISMATCH
    
    def resolve(self, resolved_by_user_id: int, resolution_notes: str) -> None:
        """
        Mark reconciliation as resolved.
        
        Args:
            resolved_by_user_id: User ID who resolved it
            resolution_notes: Explanation of resolution
        """
        self.status = ReconciliationStatus.RESOLVED
        self.notes = resolution_notes
        self.resolved_by = resolved_by_user_id
        self.resolved_at = datetime.utcnow()
        self.updated_by = resolved_by_user_id
