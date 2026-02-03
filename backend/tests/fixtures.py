"""
Test Fixtures for Business Models

This module provides pytest fixtures for creating sample business entities
(vendors, customers, orders, etc.) for testing purposes.

Usage:
    from tests.fixtures import sample_vendor, sample_customer
    
    def test_create_order(db, sample_vendor, sample_customer):
        order = Order(customer_id=sample_customer.id)
        # ... test logic
"""

import pytest
from datetime import datetime, date, timedelta
from decimal import Decimal
from sqlalchemy.orm import Session

from app.models import (
    Vendor, ProductSKU, PricingPolicy,
    Customer, Contact, Opportunity,
    Order, OrderItem,
    Resource, ResourceTag,
    VendorBill, CustomerBill, Reconciliation,
    AccountReceivable, Payment, Invoice,
    User,
)
from app.models.enums import (
    VendorType, CooperationLevel,
    CustomerType, CustomerLevel, RiskLevel,
    OpportunityStage,
    OrderType, OrderStatus,
    BillStatus, PaymentStatus, ReconciliationStatus,
    ResourceStatus,
    ProductCategory, BillingUnit,
    PolicyType, ApprovalStatus,
)


# ============================================================================
# VENDOR FIXTURES
# ============================================================================

@pytest.fixture
def sample_vendor(db: Session) -> Vendor:
    """Create a sample AWS vendor."""
    vendor = Vendor(
        name="Amazon Web Services",
        code="AWS001",
        vendor_type=VendorType.IAAS,
        cooperation_level=CooperationLevel.GOLD,
        contact_name="John Smith",
        contact_email="partner@aws.com",
        contact_phone="+1-206-555-0100",
        api_enabled=True,
        api_base_url="https://api.aws.amazon.com",
        settlement_currency="USD",
        payment_terms="Net 30",
        contract_start_date=date(2024, 1, 1),
        contract_end_date=date(2026, 12, 31),
        status="active",
    )
    db.add(vendor)
    db.commit()
    db.refresh(vendor)
    return vendor


@pytest.fixture
def sample_gcp_vendor(db: Session) -> Vendor:
    """Create a sample GCP vendor."""
    vendor = Vendor(
        name="Google Cloud Platform",
        code="GCP001",
        vendor_type=VendorType.IAAS,
        cooperation_level=CooperationLevel.SILVER,
        contact_email="partner@google.com",
        settlement_currency="USD",
        payment_terms="Net 45",
        status="active",
    )
    db.add(vendor)
    db.commit()
    db.refresh(vendor)
    return vendor


@pytest.fixture
def sample_sku(db: Session, sample_vendor: Vendor) -> ProductSKU:
    """Create a sample product SKU (EC2 instance)."""
    sku = ProductSKU(
        vendor_id=sample_vendor.id,
        sku_code="t3.medium",
        product_name="EC2 Instance - t3.medium",
        category=ProductCategory.COMPUTE,
        billing_unit=BillingUnit.HOUR,
        base_price=Decimal("0.0416"),
        currency="USD",
        description="General purpose instance with 2 vCPU and 4GB RAM",
        is_active=True,
        effective_date=date(2024, 1, 1),
    )
    db.add(sku)
    db.commit()
    db.refresh(sku)
    return sku


@pytest.fixture
def sample_storage_sku(db: Session, sample_vendor: Vendor) -> ProductSKU:
    """Create a sample storage SKU."""
    sku = ProductSKU(
        vendor_id=sample_vendor.id,
        sku_code="s3-standard",
        product_name="S3 Standard Storage",
        category=ProductCategory.STORAGE,
        billing_unit=BillingUnit.GB,
        base_price=Decimal("0.023"),
        currency="USD",
        description="Standard S3 storage",
        is_active=True,
    )
    db.add(sku)
    db.commit()
    db.refresh(sku)
    return sku


@pytest.fixture
def sample_pricing_policy(db: Session, sample_vendor: Vendor) -> PricingPolicy:
    """Create a sample pricing policy (VIP discount)."""
    policy = PricingPolicy(
        vendor_id=sample_vendor.id,
        policy_name="VIP Customer Discount",
        policy_type=PolicyType.DISCOUNT,
        target_type="CustomerLevel",
        target_value="VIP",
        discount_rate=Decimal("0.1000"),  # 10% discount
        min_amount=Decimal("1000.00"),
        effective_date=date(2024, 1, 1),
        expiry_date=date(2026, 12, 31),
        approval_status=ApprovalStatus.APPROVED,
        approved_at=datetime.utcnow(),
    )
    db.add(policy)
    db.commit()
    db.refresh(policy)
    return policy


# ============================================================================
# CUSTOMER FIXTURES
# ============================================================================

@pytest.fixture
def sample_customer(db: Session, test_user: User) -> Customer:
    """Create a sample enterprise customer."""
    customer = Customer(
        name="Tech Innovators Inc",
        code="CUST001",
        customer_type=CustomerType.ENTERPRISE,
        industry="Technology",
        region="North America",
        customer_level=CustomerLevel.VIP,
        risk_level=RiskLevel.LOW,
        credit_limit=Decimal("500000.00"),
        payment_terms="Net 30",
        sales_owner_id=test_user.id,
        status="active",
    )
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer


@pytest.fixture
def sample_smb_customer(db: Session, test_user: User) -> Customer:
    """Create a sample SMB customer."""
    customer = Customer(
        name="Small Business LLC",
        code="CUST002",
        customer_type=CustomerType.SMB,
        industry="Retail",
        region="Asia Pacific",
        customer_level=CustomerLevel.STANDARD,
        risk_level=RiskLevel.MEDIUM,
        credit_limit=Decimal("50000.00"),
        payment_terms="Net 15",
        sales_owner_id=test_user.id,
        status="active",
    )
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer


@pytest.fixture
def sample_contact(db: Session, sample_customer: Customer) -> Contact:
    """Create a sample contact."""
    contact = Contact(
        customer_id=sample_customer.id,
        name="Alice Johnson",
        email="alice.johnson@techinnovators.com",
        phone="+1-555-0123",
        position="CTO",
        is_primary=True,
    )
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact


@pytest.fixture
def sample_opportunity(db: Session, sample_customer: Customer, test_user: User) -> Opportunity:
    """Create a sample sales opportunity."""
    opportunity = Opportunity(
        customer_id=sample_customer.id,
        sales_owner_id=test_user.id,
        opportunity_name="Cloud Migration Project",
        opportunity_code="OPP20260203001",
        stage=OpportunityStage.PROPOSAL,
        probability=60,
        estimated_amount=Decimal("100000.00"),
        estimated_margin=Decimal("15000.00"),
        expected_close_date=date.today() + timedelta(days=30),
        status="Open",
    )
    db.add(opportunity)
    db.commit()
    db.refresh(opportunity)
    return opportunity


# ============================================================================
# ORDER FIXTURES
# ============================================================================

@pytest.fixture
def sample_order(db: Session, sample_customer: Customer, sample_opportunity: Opportunity, test_user: User) -> Order:
    """Create a sample order."""
    order = Order(
        customer_id=sample_customer.id,
        opportunity_id=sample_opportunity.id,
        sales_owner_id=test_user.id,
        order_number="ORD20260203001",
        order_type=OrderType.NEW_PURCHASE,
        status=OrderStatus.APPROVED,
        total_amount=Decimal("5000.00"),
        cost_amount=Decimal("4000.00"),
        margin_amount=Decimal("1000.00"),
        margin_rate=Decimal("0.2000"),
        currency="USD",
        exchange_rate=Decimal("1.000000"),
        billing_cycle="Monthly",
        start_date=date.today(),
        end_date=date.today() + timedelta(days=365),
        approved_by=test_user.id,
        approved_at=datetime.utcnow(),
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


@pytest.fixture
def sample_order_item(db: Session, sample_order: Order, sample_sku: ProductSKU) -> OrderItem:
    """Create a sample order item."""
    item = OrderItem(
        order_id=sample_order.id,
        sku_id=sample_sku.id,
        quantity=Decimal("730.00"),  # 730 hours (1 month)
        unit_price=Decimal("0.0500"),  # $0.05/hour (our price)
        unit_cost=Decimal("0.0416"),   # $0.0416/hour (vendor cost)
        discount_rate=Decimal("0.0000"),
        subtotal=Decimal("36.50"),
        item_cost=Decimal("30.37"),
        item_margin=Decimal("6.13"),
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


# ============================================================================
# RESOURCE FIXTURES
# ============================================================================

@pytest.fixture
def sample_resource(db: Session, sample_vendor: Vendor, sample_customer: Customer, sample_order: Order) -> Resource:
    """Create a sample cloud resource."""
    resource = Resource(
        vendor_id=sample_vendor.id,
        vendor_account_id="123456789012",
        resource_id="i-0abc123def456789",
        resource_type="Instance",
        resource_name="web-server-prod",
        region="us-east-1",
        customer_id=sample_customer.id,
        order_id=sample_order.id,
        project_code="PROJ001",
        status=ResourceStatus.RUNNING,
        provisioned_at=datetime.utcnow(),
    )
    db.add(resource)
    db.commit()
    db.refresh(resource)
    return resource


@pytest.fixture
def sample_resource_tag(db: Session, sample_resource: Resource) -> ResourceTag:
    """Create a sample resource tag."""
    tag = ResourceTag(
        resource_id=sample_resource.id,
        tag_key="Environment",
        tag_value="Production",
    )
    db.add(tag)
    db.commit()
    db.refresh(tag)
    return tag


# ============================================================================
# BILLING FIXTURES
# ============================================================================

@pytest.fixture
def sample_vendor_bill(db: Session, sample_vendor: Vendor, sample_resource: Resource) -> VendorBill:
    """Create a sample vendor bill."""
    bill = VendorBill(
        vendor_id=sample_vendor.id,
        bill_month="2026-02",
        vendor_account_id="123456789012",
        resource_id=sample_resource.id,
        amount=Decimal("432.50"),
        currency="USD",
        billing_item="EC2 Instance t3.medium - us-east-1",
        usage_quantity=Decimal("720.00"),
        usage_unit="Hour",
        imported_at=datetime.utcnow(),
    )
    db.add(bill)
    db.commit()
    db.refresh(bill)
    return bill


@pytest.fixture
def sample_customer_bill(db: Session, sample_customer: Customer, sample_order: Order) -> CustomerBill:
    """Create a sample customer bill."""
    bill = CustomerBill(
        customer_id=sample_customer.id,
        order_id=sample_order.id,
        bill_number="BILL20260203001",
        bill_month="2026-02",
        total_amount=Decimal("5000.00"),
        currency="USD",
        status=BillStatus.SENT,
        confirmed_at=datetime.utcnow(),
        sent_at=datetime.utcnow(),
        due_date=datetime.utcnow() + timedelta(days=30),
    )
    db.add(bill)
    db.commit()
    db.refresh(bill)
    return bill


@pytest.fixture
def sample_reconciliation(db: Session, sample_customer: Customer, sample_vendor: Vendor) -> Reconciliation:
    """Create a sample reconciliation record."""
    recon = Reconciliation(
        bill_month="2026-02",
        customer_id=sample_customer.id,
        vendor_id=sample_vendor.id,
        expected_amount=Decimal("4000.00"),
        actual_amount=Decimal("4320.00"),
        difference=Decimal("320.00"),
        difference_percentage=Decimal("8.00"),
        currency="USD",
        status=ReconciliationStatus.MISMATCH,
        notes="Usage spike detected - customer increased instance count",
    )
    db.add(recon)
    db.commit()
    db.refresh(recon)
    return recon


# ============================================================================
# FINANCE FIXTURES
# ============================================================================

@pytest.fixture
def sample_ar(db: Session, sample_customer: Customer, sample_order: Order) -> AccountReceivable:
    """Create a sample account receivable."""
    ar = AccountReceivable(
        customer_id=sample_customer.id,
        order_id=sample_order.id,
        amount=Decimal("5000.00"),
        paid_amount=Decimal("0.00"),
        outstanding_amount=Decimal("5000.00"),
        currency="USD",
        due_date=date.today() + timedelta(days=30),
        status=PaymentStatus.PENDING,
    )
    db.add(ar)
    db.commit()
    db.refresh(ar)
    return ar


@pytest.fixture
def sample_payment(db: Session, sample_customer: Customer, sample_ar: AccountReceivable, sample_customer_bill: CustomerBill) -> Payment:
    """Create a sample payment."""
    payment = Payment(
        customer_id=sample_customer.id,
        ar_id=sample_ar.id,
        customer_bill_id=sample_customer_bill.id,
        payment_method="BankTransfer",
        amount=Decimal("5000.00"),
        currency="USD",
        payment_date=date.today(),
        reference_number="TRX20260203001",
        notes="Payment for invoice BILL20260203001",
    )
    db.add(payment)
    db.commit()
    db.refresh(payment)
    
    # Update AR
    sample_ar.record_payment(Decimal("5000.00"))
    db.commit()
    
    return payment


@pytest.fixture
def sample_invoice(db: Session, sample_customer: Customer) -> Invoice:
    """Create a sample invoice."""
    invoice = Invoice(
        customer_id=sample_customer.id,
        invoice_number="INV20260203001",
        invoice_type="VAT",
        subtotal_amount=Decimal("5000.00"),
        tax_amount=Decimal("1000.00"),
        total_amount=Decimal("6000.00"),
        currency="USD",
        tax_rate=Decimal("0.2000"),
        tax_id="GB123456789",
        status="Sent",
        issue_date=date.today(),
        due_date=date.today() + timedelta(days=30),
        notes="Monthly cloud services invoice",
    )
    db.add(invoice)
    db.commit()
    db.refresh(invoice)
    return invoice


# ============================================================================
# COMPOSITE FIXTURES
# ============================================================================

@pytest.fixture
def complete_order_scenario(
    db: Session,
    sample_vendor: Vendor,
    sample_sku: ProductSKU,
    sample_customer: Customer,
    sample_opportunity: Opportunity,
    sample_order: Order,
    sample_order_item: OrderItem,
    sample_resource: Resource,
) -> dict:
    """
    Create a complete order scenario with all related entities.
    
    Returns a dictionary with all created entities for easy access.
    """
    return {
        "vendor": sample_vendor,
        "sku": sample_sku,
        "customer": sample_customer,
        "opportunity": sample_opportunity,
        "order": sample_order,
        "order_item": sample_order_item,
        "resource": sample_resource,
    }


@pytest.fixture
def complete_billing_scenario(
    db: Session,
    sample_vendor: Vendor,
    sample_customer: Customer,
    sample_order: Order,
    sample_vendor_bill: VendorBill,
    sample_customer_bill: CustomerBill,
    sample_reconciliation: Reconciliation,
) -> dict:
    """
    Create a complete billing scenario with all related entities.
    
    Returns a dictionary with all created entities.
    """
    return {
        "vendor": sample_vendor,
        "customer": sample_customer,
        "order": sample_order,
        "vendor_bill": sample_vendor_bill,
        "customer_bill": sample_customer_bill,
        "reconciliation": sample_reconciliation,
    }


@pytest.fixture
def complete_finance_scenario(
    db: Session,
    sample_customer: Customer,
    sample_order: Order,
    sample_customer_bill: CustomerBill,
    sample_ar: AccountReceivable,
    sample_payment: Payment,
    sample_invoice: Invoice,
) -> dict:
    """
    Create a complete finance scenario with all related entities.
    
    Returns a dictionary with all created entities.
    """
    return {
        "customer": sample_customer,
        "order": sample_order,
        "customer_bill": sample_customer_bill,
        "ar": sample_ar,
        "payment": sample_payment,
        "invoice": sample_invoice,
    }
