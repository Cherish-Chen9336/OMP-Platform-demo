"""
Order Management Models

This module contains models for managing customer orders and order items.

Entities:
- Order: Customer purchase orders
- OrderItem: Individual line items within an order (products/services)
"""

from datetime import datetime, date
from decimal import Decimal
from typing import Optional, List
from sqlalchemy import (
    Column, String, Integer, Numeric, Boolean, DateTime, Date,
    ForeignKey, Enum as SQLEnum, Index, CheckConstraint, event
)
from sqlalchemy.orm import relationship, Session
from app.core.database import Base
from app.models.base import BaseModel
from app.models.enums import OrderType, OrderStatus


class Order(Base, BaseModel):
    """
    Customer purchase order.
    
    Represents a customer's purchase of cloud services or products.
    Orders can be for new purchases, renewals, upgrades, downgrades, or migrations.
    
    Order Lifecycle:
    1. Draft: Being created/edited
    2. PendingApproval: Submitted for approval (large orders)
    3. Approved: Ready for delivery/provisioning
    4. InDelivery: Resources being provisioned
    5. Delivered: Resources are active
    6. Settled: Fully billed and paid
    7. Cancelled: Order cancelled (can happen at any stage)
    
    Business Rules:
    - Order number is auto-generated (e.g., ORD20260203001)
    - Total amounts are calculated from order items
    - Margin = Revenue - Cost
    - Exchange rate is locked at approval for multi-currency
    - Billing cycle determines how often customer is charged
    - Large orders may require manager approval
    
    Financial Calculations:
    - total_amount: Total revenue (what we charge customer)
    - cost_amount: Total cost (what vendor charges us)
    - margin_amount: Profit (total_amount - cost_amount)
    - margin_rate: Profit percentage (margin_amount / total_amount)
    """
    
    __tablename__ = "orders"
    
    # ========================================================================
    # RELATIONSHIPS
    # ========================================================================
    
    customer_id = Column(
        Integer,
        ForeignKey("customers.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
        comment="Customer placing this order"
    )
    
    opportunity_id = Column(
        Integer,
        ForeignKey("opportunities.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="Opportunity that led to this order (optional)"
    )
    
    sales_owner_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
        comment="Sales rep responsible for this order"
    )
    
    # ========================================================================
    # ORDER IDENTIFICATION
    # ========================================================================
    
    order_number = Column(
        String(20),
        unique=True,
        nullable=False,
        index=True,
        comment="Auto-generated unique order number (e.g., 'ORD20260203001')"
    )
    
    order_type = Column(
        SQLEnum(OrderType),
        nullable=False,
        index=True,
        comment="Type of order (NewPurchase, Renewal, Upgrade, etc.)"
    )
    
    status = Column(
        SQLEnum(OrderStatus),
        default=OrderStatus.DRAFT,
        nullable=False,
        index=True,
        comment="Order status"
    )
    
    # ========================================================================
    # FINANCIAL TOTALS
    # ========================================================================
    
    total_amount = Column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False,
        comment="Total order amount (revenue)"
    )
    
    cost_amount = Column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False,
        comment="Total cost from vendors"
    )
    
    margin_amount = Column(
        Numeric(15, 2),
        default=Decimal("0.00"),
        nullable=False,
        comment="Profit amount (total_amount - cost_amount)"
    )
    
    margin_rate = Column(
        Numeric(5, 4),
        default=Decimal("0.0000"),
        nullable=False,
        comment="Profit margin percentage (margin_amount / total_amount)"
    )
    
    # ========================================================================
    # CURRENCY & EXCHANGE
    # ========================================================================
    
    currency = Column(
        String(3),
        default="USD",
        nullable=False,
        comment="Order currency (ISO 4217 code)"
    )
    
    exchange_rate = Column(
        Numeric(10, 6),
        default=Decimal("1.000000"),
        nullable=False,
        comment="Exchange rate locked at approval (for multi-currency)"
    )
    
    # ========================================================================
    # BILLING TERMS
    # ========================================================================
    
    billing_cycle = Column(
        String(20),
        nullable=False,
        comment="Billing frequency (Monthly, Quarterly, Yearly, OneTime)"
    )
    
    start_date = Column(
        Date,
        nullable=True,
        index=True,
        comment="Service start date"
    )
    
    end_date = Column(
        Date,
        nullable=True,
        comment="Service end date (for fixed-term contracts)"
    )
    
    # ========================================================================
    # APPROVAL TRACKING
    # ========================================================================
    
    approved_by = Column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        comment="Manager who approved this order"
    )
    
    approved_at = Column(
        DateTime,
        nullable=True,
        comment="When order was approved"
    )
    
    # ========================================================================
    # RELATIONSHIPS
    # ========================================================================
    
    customer = relationship(
        "Customer",
        back_populates="orders",
        lazy="select"
    )
    
    opportunity = relationship(
        "Opportunity",
        back_populates="orders",
        lazy="select"
    )
    
    order_items = relationship(
        "OrderItem",
        back_populates="order",
        lazy="select",
        cascade="all, delete-orphan"
    )
    
    resources = relationship(
        "Resource",
        back_populates="order",
        lazy="select"
    )
    
    bills = relationship(
        "CustomerBill",
        back_populates="order",
        lazy="select"
    )
    
    # ========================================================================
    # CONSTRAINTS & INDEXES
    # ========================================================================
    
    __table_args__ = (
        CheckConstraint("total_amount >= 0", name="check_order_total_amount"),
        CheckConstraint("cost_amount >= 0", name="check_order_cost_amount"),
        CheckConstraint("margin_rate >= -1 AND margin_rate <= 1", 
                       name="check_order_margin_rate"),
        CheckConstraint("exchange_rate > 0", name="check_exchange_rate"),
        CheckConstraint("billing_cycle IN ('Monthly', 'Quarterly', 'Yearly', 'OneTime')", 
                       name="check_billing_cycle"),
        Index("ix_orders_customer_status", "customer_id", "status"),
        Index("ix_orders_dates", "start_date", "end_date"),
        Index("ix_orders_type_status", "order_type", "status"),
        {"comment": "Customer purchase orders"}
    )
    
    def __repr__(self) -> str:
        return f"<Order(number={self.order_number}, customer_id={self.customer_id}, status={self.status})>"
    
    def calculate_totals(self) -> None:
        """
        Recalculate order totals from order items.
        
        Should be called whenever order items are added, removed, or modified.
        Updates: total_amount, cost_amount, margin_amount, margin_rate
        """
        if not self.order_items:
            self.total_amount = Decimal("0.00")
            self.cost_amount = Decimal("0.00")
            self.margin_amount = Decimal("0.00")
            self.margin_rate = Decimal("0.0000")
            return
        
        # Sum up all items
        self.total_amount = sum(
            (item.subtotal for item in self.order_items),
            Decimal("0.00")
        )
        self.cost_amount = sum(
            (item.item_cost for item in self.order_items),
            Decimal("0.00")
        )
        
        # Calculate margin
        self.margin_amount = self.total_amount - self.cost_amount
        
        # Calculate margin rate (avoid division by zero)
        if self.total_amount > 0:
            self.margin_rate = self.margin_amount / self.total_amount
        else:
            self.margin_rate = Decimal("0.0000")
    
    def can_be_approved(self) -> tuple[bool, Optional[str]]:
        """
        Check if order can be approved.
        
        Returns:
            Tuple of (can_approve, reason_if_cannot)
        """
        if self.status != OrderStatus.PENDING_APPROVAL:
            return False, f"Order is not pending approval (current status: {self.status})"
        
        if not self.order_items:
            return False, "Order has no items"
        
        if self.total_amount <= 0:
            return False, "Order total must be greater than zero"
        
        return True, None
    
    def approve(self, approved_by_user_id: int) -> None:
        """
        Approve the order.
        
        Args:
            approved_by_user_id: User ID of approver
            
        Raises:
            ValueError: If order cannot be approved
        """
        can_approve, reason = self.can_be_approved()
        if not can_approve:
            raise ValueError(reason)
        
        self.status = OrderStatus.APPROVED
        self.approved_by = approved_by_user_id
        self.approved_at = datetime.utcnow()
        self.updated_by = approved_by_user_id
    
    def cancel(self, cancelled_by_user_id: Optional[int] = None, reason: Optional[str] = None) -> None:
        """
        Cancel the order.
        
        Args:
            cancelled_by_user_id: User ID who cancelled the order
            reason: Cancellation reason (stored in notes/logs)
        """
        # Can't cancel if already delivered or settled
        if self.status in [OrderStatus.DELIVERED, OrderStatus.SETTLED]:
            raise ValueError(f"Cannot cancel order in {self.status} status")
        
        self.status = OrderStatus.CANCELLED
        if cancelled_by_user_id:
            self.updated_by = cancelled_by_user_id
    
    def is_active(self) -> bool:
        """Check if order is active (not cancelled or soft deleted)."""
        return self.status != OrderStatus.CANCELLED and not self.is_deleted


class OrderItem(Base, BaseModel):
    """
    Individual line item within an order.
    
    Represents a specific product/service being purchased in an order.
    Each order can have multiple items (e.g., compute + storage + database).
    
    Business Rules:
    - Each item links to a ProductSKU (vendor's catalog)
    - Quantity can be fractional (e.g., 2.5 TB of storage)
    - Unit price is what we charge the customer
    - Unit cost is what the vendor charges us
    - Discount can be applied (0.1000 = 10% off)
    - Subtotal = quantity * unit_price * (1 - discount_rate)
    - Item cost = quantity * unit_cost
    - Item margin = subtotal - item_cost
    
    Example:
    - Product: AWS EC2 t3.medium
    - Quantity: 2 (instances)
    - Unit Price: $50/month (what we charge)
    - Unit Cost: $40/month (what AWS charges us)
    - Discount: 10% (0.1000)
    - Subtotal: 2 * $50 * (1 - 0.1) = $90
    - Item Cost: 2 * $40 = $80
    - Item Margin: $90 - $80 = $10
    """
    
    __tablename__ = "order_items"
    
    # ========================================================================
    # RELATIONSHIPS
    # ========================================================================
    
    order_id = Column(
        Integer,
        ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Order this item belongs to"
    )
    
    sku_id = Column(
        Integer,
        ForeignKey("product_skus.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
        comment="Product SKU being purchased"
    )
    
    # ========================================================================
    # QUANTITY & PRICING
    # ========================================================================
    
    quantity = Column(
        Numeric(15, 4),
        nullable=False,
        comment="Quantity being purchased (can be fractional)"
    )
    
    unit_price = Column(
        Numeric(15, 4),
        nullable=False,
        comment="Price per unit (what we charge customer)"
    )
    
    unit_cost = Column(
        Numeric(15, 4),
        nullable=False,
        comment="Cost per unit (what vendor charges us)"
    )
    
    discount_rate = Column(
        Numeric(5, 4),
        default=Decimal("0.0000"),
        nullable=False,
        comment="Discount percentage as decimal (e.g., 0.1000 for 10%)"
    )
    
    # ========================================================================
    # CALCULATED AMOUNTS
    # ========================================================================
    
    subtotal = Column(
        Numeric(15, 2),
        nullable=False,
        comment="Line total (quantity * unit_price * (1 - discount_rate))"
    )
    
    item_cost = Column(
        Numeric(15, 2),
        nullable=False,
        comment="Total cost for this item (quantity * unit_cost)"
    )
    
    item_margin = Column(
        Numeric(15, 2),
        nullable=False,
        comment="Profit for this item (subtotal - item_cost)"
    )
    
    # ========================================================================
    # RELATIONSHIPS
    # ========================================================================
    
    order = relationship(
        "Order",
        back_populates="order_items",
        lazy="select"
    )
    
    product_sku = relationship(
        "ProductSKU",
        back_populates="order_items",
        lazy="select"
    )
    
    # ========================================================================
    # CONSTRAINTS & INDEXES
    # ========================================================================
    
    __table_args__ = (
        CheckConstraint("quantity > 0", name="check_item_quantity"),
        CheckConstraint("unit_price >= 0", name="check_item_unit_price"),
        CheckConstraint("unit_cost >= 0", name="check_item_unit_cost"),
        CheckConstraint("discount_rate >= 0 AND discount_rate <= 1", 
                       name="check_item_discount_rate"),
        CheckConstraint("subtotal >= 0", name="check_item_subtotal"),
        CheckConstraint("item_cost >= 0", name="check_item_cost"),
        Index("ix_order_items_order_sku", "order_id", "sku_id"),
        {"comment": "Individual line items within orders"}
    )
    
    def __repr__(self) -> str:
        return f"<OrderItem(order_id={self.order_id}, sku_id={self.sku_id}, quantity={self.quantity})>"
    
    def calculate_amounts(self) -> None:
        """
        Calculate subtotal, item_cost, and item_margin.
        
        Should be called whenever quantity, unit_price, unit_cost, or discount_rate changes.
        """
        # Calculate subtotal (with discount applied)
        price_after_discount = self.unit_price * (Decimal("1") - self.discount_rate)
        self.subtotal = self.quantity * price_after_discount
        
        # Calculate cost
        self.item_cost = self.quantity * self.unit_cost
        
        # Calculate margin
        self.item_margin = self.subtotal - self.item_cost


# ============================================================================
# EVENT LISTENERS
# ============================================================================

@event.listens_for(OrderItem, 'before_insert')
@event.listens_for(OrderItem, 'before_update')
def calculate_order_item_amounts(mapper, connection, target: OrderItem):
    """
    Automatically calculate order item amounts before insert/update.
    
    This ensures amounts are always calculated consistently.
    """
    target.calculate_amounts()


@event.listens_for(OrderItem, 'after_insert')
@event.listens_for(OrderItem, 'after_update')
@event.listens_for(OrderItem, 'after_delete')
def update_order_totals_on_item_change(mapper, connection, target: OrderItem):
    """
    Update order totals when items change.
    
    This keeps order totals in sync with item changes.
    Note: This runs in the same transaction, so order will be updated atomically.
    """
    # Get the order from the session
    session = Session.object_session(target)
    if session and target.order_id:
        order = session.query(Order).filter(Order.id == target.order_id).first()
        if order:
            order.calculate_totals()
