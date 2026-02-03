"""
Finance Management Models

This module contains models for financial management and accounting.

Entities:
- AccountReceivable: Money owed to us by customers (AR)
- Payment: Customer payments received
- Invoice: Formal invoices issued to customers
"""

from datetime import datetime, date
from decimal import Decimal
from typing import Optional
from sqlalchemy import (
    Column, String, Integer, Numeric, DateTime, Date, Text,
    ForeignKey, Enum as SQLEnum, Index, CheckConstraint
)
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.models.base import BaseModel
from app.models.enums import PaymentStatus


class AccountReceivable(Base, BaseModel):
    """
    Account Receivable (AR) - Money owed by customers.
    
    Represents amounts due from customers for services provided.
    Essential for:
    - Cash flow management
    - Collection tracking
    - Aging reports
    - Credit control
    
    Business Rules:
    - Created when customer bill is confirmed
    - Linked to order or invoice for traceability
    - Due date determines payment deadline
    - Status tracks collection progress
    - Can receive partial payments
    - Outstanding balance = AR amount - sum of payments
    
    AR Lifecycle:
    1. Pending: Bill sent, payment expected
    2. PartialPaid: Some payment received
    3. Paid: Fully paid
    4. Overdue: Past due date
    5. WrittenOff: Uncollectable (bad debt)
    
    Example:
    - Customer: CUST001
    - Amount: $5,000
    - Due Date: 2026-03-15 (Net 30)
    - Status: Pending
    - Linked to: Order ORD20260203001
    """
    
    __tablename__ = "account_receivables"
    
    # ========================================================================
    # CUSTOMER RELATIONSHIP
    # ========================================================================
    
    customer_id = Column(
        Integer,
        ForeignKey("customers.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
        comment="Customer who owes this amount"
    )
    
    # ========================================================================
    # LINKED DOCUMENTS
    # ========================================================================
    
    order_id = Column(
        Integer,
        ForeignKey("orders.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="Related order (if applicable)"
    )
    
    invoice_id = Column(
        Integer,
        ForeignKey("invoices.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="Related invoice (if formal invoice issued)"
    )
    
    # ========================================================================
    # AMOUNT
    # ========================================================================
    
    amount = Column(
        Numeric(15, 2),
        nullable=False,
        comment="Total amount receivable"
    )
    
    paid_amount = Column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False,
        comment="Amount already paid"
    )
    
    outstanding_amount = Column(
        Numeric(15, 2),
        nullable=False,
        comment="Remaining amount to be paid (amount - paid_amount)"
    )
    
    currency = Column(
        String(3),
        default="USD",
        nullable=False,
        comment="Currency (ISO 4217 code)"
    )
    
    # ========================================================================
    # PAYMENT TERMS
    # ========================================================================
    
    due_date = Column(
        Date,
        nullable=False,
        index=True,
        comment="Payment due date"
    )
    
    # ========================================================================
    # STATUS
    # ========================================================================
    
    status = Column(
        SQLEnum(PaymentStatus),
        default=PaymentStatus.PENDING,
        nullable=False,
        index=True,
        comment="Payment status"
    )
    
    # ========================================================================
    # RELATIONSHIPS
    # ========================================================================
    
    customer = relationship(
        "Customer",
        back_populates="account_receivables",
        lazy="select"
    )
    
    order = relationship(
        "Order",
        lazy="select"
    )
    
    invoice = relationship(
        "Invoice",
        back_populates="account_receivables",
        lazy="select"
    )
    
    payments = relationship(
        "Payment",
        back_populates="account_receivable",
        lazy="select"
    )
    
    # ========================================================================
    # CONSTRAINTS & INDEXES
    # ========================================================================
    
    __table_args__ = (
        CheckConstraint("amount >= 0", name="check_ar_amount"),
        CheckConstraint("paid_amount >= 0", name="check_ar_paid_amount"),
        CheckConstraint("outstanding_amount >= 0", name="check_ar_outstanding"),
        CheckConstraint("paid_amount <= amount", name="check_ar_paid_not_exceeds"),
        Index("ix_ar_customer_status", "customer_id", "status"),
        Index("ix_ar_due_date_status", "due_date", "status"),
        {"comment": "Accounts receivable - money owed by customers"}
    )
    
    def __repr__(self) -> str:
        return f"<AccountReceivable(id={self.id}, customer_id={self.customer_id}, amount={self.amount}, status={self.status})>"
    
    def calculate_outstanding(self) -> None:
        """Calculate outstanding amount."""
        self.outstanding_amount = self.amount - self.paid_amount
    
    def record_payment(self, payment_amount: Decimal) -> None:
        """
        Record a payment against this AR.
        
        Args:
            payment_amount: Amount paid
            
        Raises:
            ValueError: If payment exceeds outstanding amount
        """
        if payment_amount > self.outstanding_amount:
            raise ValueError(f"Payment amount {payment_amount} exceeds outstanding {self.outstanding_amount}")
        
        self.paid_amount += payment_amount
        self.calculate_outstanding()
        
        # Update status
        if self.outstanding_amount == 0:
            self.status = PaymentStatus.PAID
        elif self.paid_amount > 0:
            self.status = PaymentStatus.PARTIAL_PAID
    
    def mark_as_overdue(self) -> None:
        """Mark AR as overdue (called by scheduled job)."""
        if self.status in [PaymentStatus.PENDING, PaymentStatus.PARTIAL_PAID]:
            if date.today() > self.due_date:
                self.status = PaymentStatus.OVERDUE
    
    def write_off(self, written_off_by: Optional[int] = None, reason: Optional[str] = None) -> None:
        """
        Write off uncollectable debt.
        
        Args:
            written_off_by: User ID who approved write-off
            reason: Reason for write-off
        """
        self.status = PaymentStatus.WRITTEN_OFF
        if written_off_by:
            self.updated_by = written_off_by
        # Note: Reason can be stored in a separate notes field or audit log


class Payment(Base, BaseModel):
    """
    Customer payment record.
    
    Represents actual money received from customers.
    Essential for:
    - Cash flow tracking
    - AR reconciliation
    - Financial reporting
    - Audit trail
    
    Business Rules:
    - Payments are linked to customers
    - Can be linked to specific AR (if payment is allocated)
    - Payment method tracks how payment was received
    - Reference number is bank/transaction reference
    - Multiple payments can be applied to one AR (installments)
    - One payment can cover multiple ARs (bulk payment)
    
    Payment Methods:
    - BankTransfer: Wire transfer, ACH
    - Check: Physical/digital check
    - Cash: Cash payment (rare for B2B)
    - CreditCard: Credit card payment
    - Other: Other payment methods
    
    Example:
    - Customer: CUST001
    - Amount: $5,000
    - Method: BankTransfer
    - Date: 2026-03-10
    - Reference: TRX123456789
    - Applied to: AR #12345
    """
    
    __tablename__ = "payments"
    
    # ========================================================================
    # CUSTOMER RELATIONSHIP
    # ========================================================================
    
    customer_id = Column(
        Integer,
        ForeignKey("customers.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
        comment="Customer who made the payment"
    )
    
    # ========================================================================
    # AR ALLOCATION (OPTIONAL)
    # ========================================================================
    
    ar_id = Column(
        Integer,
        ForeignKey("account_receivables.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="Account receivable this payment is applied to (optional)"
    )
    
    customer_bill_id = Column(
        Integer,
        ForeignKey("customer_bills.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="Customer bill this payment is for (optional)"
    )
    
    # ========================================================================
    # PAYMENT DETAILS
    # ========================================================================
    
    payment_method = Column(
        String(50),
        nullable=False,
        comment="Payment method (BankTransfer, Check, Cash, CreditCard, Other)"
    )
    
    amount = Column(
        Numeric(15, 2),
        nullable=False,
        comment="Payment amount"
    )
    
    currency = Column(
        String(3),
        default="USD",
        nullable=False,
        comment="Currency (ISO 4217 code)"
    )
    
    payment_date = Column(
        Date,
        nullable=False,
        index=True,
        comment="Date payment was received"
    )
    
    reference_number = Column(
        String(100),
        nullable=True,
        index=True,
        comment="Bank reference, check number, or transaction ID"
    )
    
    # ========================================================================
    # NOTES
    # ========================================================================
    
    notes = Column(
        Text,
        nullable=True,
        comment="Additional payment notes"
    )
    
    # ========================================================================
    # RELATIONSHIPS
    # ========================================================================
    
    customer = relationship(
        "Customer",
        back_populates="payments",
        lazy="select"
    )
    
    account_receivable = relationship(
        "AccountReceivable",
        back_populates="payments",
        lazy="select"
    )
    
    customer_bill = relationship(
        "CustomerBill",
        back_populates="payments",
        lazy="select"
    )
    
    # ========================================================================
    # CONSTRAINTS & INDEXES
    # ========================================================================
    
    __table_args__ = (
        CheckConstraint("amount > 0", name="check_payment_amount"),
        CheckConstraint("payment_method IN ('BankTransfer', 'Check', 'Cash', 'CreditCard', 'Other')", 
                       name="check_payment_method"),
        Index("ix_payments_customer_date", "customer_id", "payment_date"),
        Index("ix_payments_date", "payment_date"),
        {"comment": "Customer payments received"}
    )
    
    def __repr__(self) -> str:
        return f"<Payment(id={self.id}, customer_id={self.customer_id}, amount={self.amount}, date={self.payment_date})>"


class Invoice(Base, BaseModel):
    """
    Formal invoice issued to customer.
    
    Represents formal billing documents with tax calculations.
    More formal than CustomerBill - typically used for:
    - Legal/compliance requirements
    - VAT/tax invoicing
    - International customers
    - Enterprise customers requiring formal invoices
    
    Business Rules:
    - Invoice number is auto-generated and unique
    - Can be VAT invoice or standard invoice
    - Tax amount calculated based on customer location
    - Status workflow: Draft → Sent → Paid → Cancelled
    - Creates AR when sent
    - Multiple ARs can link to one invoice
    
    Invoice vs. CustomerBill:
    - Invoice: Formal, legal document with tax details
    - CustomerBill: Internal billing record, simpler
    
    Example:
    - Customer: CUST001
    - Invoice Number: INV20260203001
    - Type: VAT
    - Subtotal: $5,000
    - Tax (20%): $1,000
    - Total: $6,000
    - Status: Sent
    """
    
    __tablename__ = "invoices"
    
    # ========================================================================
    # CUSTOMER RELATIONSHIP
    # ========================================================================
    
    customer_id = Column(
        Integer,
        ForeignKey("customers.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
        comment="Customer this invoice is for"
    )
    
    # ========================================================================
    # INVOICE IDENTIFICATION
    # ========================================================================
    
    invoice_number = Column(
        String(20),
        unique=True,
        nullable=False,
        index=True,
        comment="Auto-generated unique invoice number (e.g., 'INV20260203001')"
    )
    
    invoice_type = Column(
        String(20),
        nullable=False,
        comment="Invoice type (VAT, Standard, Proforma, Credit)"
    )
    
    # ========================================================================
    # AMOUNTS
    # ========================================================================
    
    subtotal_amount = Column(
        Numeric(15, 2),
        nullable=False,
        comment="Subtotal before tax"
    )
    
    tax_amount = Column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False,
        comment="Tax amount (VAT, sales tax, etc.)"
    )
    
    total_amount = Column(
        Numeric(15, 2),
        nullable=False,
        comment="Total amount (subtotal + tax)"
    )
    
    currency = Column(
        String(3),
        default="USD",
        nullable=False,
        comment="Currency (ISO 4217 code)"
    )
    
    # ========================================================================
    # TAX DETAILS
    # ========================================================================
    
    tax_rate = Column(
        Numeric(5, 4),
        nullable=True,
        comment="Tax rate applied (e.g., 0.2000 for 20%)"
    )
    
    tax_id = Column(
        String(100),
        nullable=True,
        comment="Customer's tax ID / VAT number"
    )
    
    # ========================================================================
    # STATUS & DATES
    # ========================================================================
    
    status = Column(
        String(20),
        default="Draft",
        nullable=False,
        index=True,
        comment="Invoice status (Draft/Sent/Paid/Cancelled)"
    )
    
    issue_date = Column(
        Date,
        nullable=False,
        index=True,
        comment="Date invoice was issued"
    )
    
    due_date = Column(
        Date,
        nullable=True,
        comment="Payment due date"
    )
    
    paid_date = Column(
        Date,
        nullable=True,
        comment="Date invoice was fully paid"
    )
    
    # ========================================================================
    # NOTES
    # ========================================================================
    
    notes = Column(
        Text,
        nullable=True,
        comment="Additional invoice notes or terms"
    )
    
    # ========================================================================
    # RELATIONSHIPS
    # ========================================================================
    
    customer = relationship(
        "Customer",
        back_populates="invoices",
        lazy="select"
    )
    
    account_receivables = relationship(
        "AccountReceivable",
        back_populates="invoice",
        lazy="select"
    )
    
    # ========================================================================
    # CONSTRAINTS & INDEXES
    # ========================================================================
    
    __table_args__ = (
        CheckConstraint("subtotal_amount >= 0", name="check_invoice_subtotal"),
        CheckConstraint("tax_amount >= 0", name="check_invoice_tax"),
        CheckConstraint("total_amount >= 0", name="check_invoice_total"),
        CheckConstraint("total_amount = subtotal_amount + tax_amount", 
                       name="check_invoice_total_calculation"),
        CheckConstraint("status IN ('Draft', 'Sent', 'Paid', 'Cancelled')", 
                       name="check_invoice_status"),
        CheckConstraint("invoice_type IN ('VAT', 'Standard', 'Proforma', 'Credit')", 
                       name="check_invoice_type"),
        Index("ix_invoices_customer_date", "customer_id", "issue_date"),
        Index("ix_invoices_status", "status"),
        {"comment": "Formal invoices issued to customers"}
    )
    
    def __repr__(self) -> str:
        return f"<Invoice(number={self.invoice_number}, customer_id={self.customer_id}, total={self.total_amount})>"
    
    def calculate_totals(self) -> None:
        """Calculate tax and total amounts."""
        if self.tax_rate:
            self.tax_amount = self.subtotal_amount * self.tax_rate
        self.total_amount = self.subtotal_amount + self.tax_amount
    
    def mark_as_sent(self, sent_by: Optional[int] = None) -> None:
        """
        Mark invoice as sent to customer.
        
        Args:
            sent_by: User ID who sent the invoice
        """
        if self.status != "Draft":
            raise ValueError(f"Cannot send invoice in {self.status} status")
        
        self.status = "Sent"
        if sent_by:
            self.updated_by = sent_by
    
    def mark_as_paid(self, paid_by: Optional[int] = None) -> None:
        """
        Mark invoice as fully paid.
        
        Args:
            paid_by: User ID who recorded the payment
        """
        self.status = "Paid"
        self.paid_date = date.today()
        if paid_by:
            self.updated_by = paid_by
    
    def cancel(self, cancelled_by: Optional[int] = None, reason: Optional[str] = None) -> None:
        """
        Cancel the invoice.
        
        Args:
            cancelled_by: User ID who cancelled the invoice
            reason: Cancellation reason
        """
        if self.status == "Paid":
            raise ValueError("Cannot cancel a paid invoice")
        
        self.status = "Cancelled"
        if reason:
            self.notes = f"{self.notes or ''}\nCancelled: {reason}".strip()
        if cancelled_by:
            self.updated_by = cancelled_by
