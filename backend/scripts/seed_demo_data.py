"""
Demo Data Seeder for OMP Platform

This script seeds the database with realistic demo data for testing and demonstration.

Creates:
- Demo admin user
- Sample cloud vendors (AWS, GCP, Azure)
- Sample customers (Enterprise, SMB)
- Sample product SKUs
- Sample orders with items
- Sample contacts

⚠️ WARNING: This will DELETE all existing data before seeding!
Only use in development environments.

Usage:
    cd backend
    source venv/bin/activate
    python scripts/seed_demo_data.py
"""

import sys
from pathlib import Path

# Add parent directory to path so we can import app modules
sys.path.append(str(Path(__file__).parent.parent))

from datetime import datetime, timedelta
from decimal import Decimal

from sqlalchemy import select
from app.core.database import SessionLocal
from app.models.user import User
from app.models.vendor import Vendor, ProductSKU, PricingPolicy
from app.models.customer import Customer, Contact, Opportunity
from app.models.order import Order, OrderItem
from app.models.enums import (
    VendorType,
    CooperationLevel,
    CustomerType,
    CustomerLevel,
    RiskLevel,
    OpportunityStage,
    OrderType,
    OrderStatus,
    ProductCategory,
    BillingUnit,
    PolicyType,
    ApprovalStatus,
)
from app.core.security import get_password_hash


def clear_demo_data(db):
    """Clear all existing demo data."""
    print("🧹 Clearing existing demo data...")
    
    # Delete in reverse order of dependencies
    db.query(OrderItem).delete()
    db.query(Order).delete()
    db.query(Opportunity).delete()
    db.query(Contact).delete()
    db.query(Customer).delete()
    db.query(PricingPolicy).delete()
    db.query(ProductSKU).delete()
    db.query(Vendor).delete()
    
    # Keep admin user, delete others
    db.query(User).filter(User.email != "test@omp.com").delete()
    
    db.commit()
    print("✅ Cleared existing data")


def create_admin_user(db):
    """Create demo admin user."""
    print("\n👤 Creating demo admin user...")
    
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == "test@omp.com").first()
    
    if existing_user:
        print("   ⏭️  Admin user already exists, skipping...")
        return existing_user
    
    admin = User(
        email="test@omp.com",
        username="testadmin",
        full_name="Demo Admin",
        hashed_password=get_password_hash("Test123456"),
        is_active=True,
        is_superuser=True,
        role="admin",
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    
    print(f"   ✅ Created admin user: {admin.email} / Test123456")
    return admin


def create_vendors(db, admin):
    """Create demo cloud vendors."""
    print("\n☁️  Creating demo vendors...")
    
    vendors_data = [
        {
            "name": "Amazon Web Services",
            "code": "AWS001",
            "vendor_type": VendorType.IAAS,
            "cooperation_level": CooperationLevel.GOLD,
            "contact_name": "AWS Partner Team",
            "contact_email": "partner@aws-demo.example.com",
            "contact_phone": "+1-555-0001",
            "api_enabled": True,
            "api_base_url": "https://api.aws.example.com",
            "settlement_currency": "USD",
            "payment_terms": "Net 30",
            "status": "Active",
            "contract_start_date": datetime.now().date(),
            "contract_end_date": (datetime.now() + timedelta(days=365)).date(),
        },
        {
            "name": "Google Cloud Platform",
            "code": "GCP001",
            "vendor_type": VendorType.IAAS,
            "cooperation_level": CooperationLevel.PLATINUM,
            "contact_name": "GCP Partner Team",
            "contact_email": "partner@gcp-demo.example.com",
            "contact_phone": "+1-555-0002",
            "api_enabled": True,
            "api_base_url": "https://api.gcp.example.com",
            "settlement_currency": "USD",
            "payment_terms": "Net 30",
            "status": "Active",
            "contract_start_date": datetime.now().date(),
            "contract_end_date": (datetime.now() + timedelta(days=365)).date(),
        },
        {
            "name": "Microsoft Azure",
            "code": "AZR001",
            "vendor_type": VendorType.IAAS,
            "cooperation_level": CooperationLevel.GOLD,
            "contact_name": "Azure Partner Team",
            "contact_email": "partner@azure-demo.example.com",
            "contact_phone": "+1-555-0003",
            "api_enabled": False,
            "settlement_currency": "USD",
            "payment_terms": "Net 45",
            "status": "Active",
            "contract_start_date": datetime.now().date(),
            "contract_end_date": (datetime.now() + timedelta(days=365)).date(),
        },
        {
            "name": "Alibaba Cloud",
            "code": "ALI001",
            "vendor_type": VendorType.IAAS,
            "cooperation_level": CooperationLevel.SILVER,
            "contact_name": "Aliyun Team",
            "contact_email": "partner@aliyun-demo.example.com",
            "contact_phone": "+86-555-0001",
            "api_enabled": True,
            "api_base_url": "https://api.aliyun.example.com",
            "settlement_currency": "CNY",
            "payment_terms": "Net 30",
            "status": "Active",
            "contract_start_date": datetime.now().date(),
            "contract_end_date": (datetime.now() + timedelta(days=365)).date(),
        },
    ]
    
    vendors = []
    for vendor_data in vendors_data:
        vendor = Vendor(**vendor_data, created_by=admin.id)
        db.add(vendor)
        vendors.append(vendor)
    
    db.commit()
    
    for vendor in vendors:
        db.refresh(vendor)
        print(f"   ✅ {vendor.code} - {vendor.name}")
    
    return vendors


def create_product_skus(db, vendors, admin):
    """Create demo product SKUs."""
    print("\n📦 Creating demo product SKUs...")
    
    skus_data = [
        # AWS Products
        {
            "vendor_id": vendors[0].id,
            "sku_code": "EC2-T3-MEDIUM",
            "product_name": "EC2 Instance - t3.medium",
            "category": ProductCategory.COMPUTE,
            "billing_unit": BillingUnit.HOUR,
            "base_price": Decimal("0.0416"),
            "currency": "USD",
            "description": "2 vCPU, 4 GiB Memory, Up to 5 Gbps network",
            "is_active": True,
            "effective_date": datetime.now(),
        },
        {
            "vendor_id": vendors[0].id,
            "sku_code": "S3-STANDARD",
            "product_name": "S3 Storage - Standard",
            "category": ProductCategory.STORAGE,
            "billing_unit": BillingUnit.GB,
            "base_price": Decimal("0.023"),
            "currency": "USD",
            "description": "Object storage with 11 9s durability",
            "is_active": True,
            "effective_date": datetime.now(),
        },
        {
            "vendor_id": vendors[0].id,
            "sku_code": "RDS-MYSQL-M5-LARGE",
            "product_name": "RDS MySQL - db.m5.large",
            "category": ProductCategory.DATABASE,
            "billing_unit": BillingUnit.HOUR,
            "base_price": Decimal("0.192"),
            "currency": "USD",
            "description": "2 vCPU, 8 GiB Memory, MySQL 8.0",
            "is_active": True,
            "effective_date": datetime.now(),
        },
        # GCP Products
        {
            "vendor_id": vendors[1].id,
            "sku_code": "GCE-N1-STANDARD-4",
            "product_name": "Compute Engine - n1-standard-4",
            "category": ProductCategory.COMPUTE,
            "billing_unit": BillingUnit.HOUR,
            "base_price": Decimal("0.19"),
            "currency": "USD",
            "description": "4 vCPU, 15 GiB Memory",
            "is_active": True,
            "effective_date": datetime.now(),
        },
        {
            "vendor_id": vendors[1].id,
            "sku_code": "GCS-STANDARD",
            "product_name": "Cloud Storage - Standard",
            "category": ProductCategory.STORAGE,
            "billing_unit": BillingUnit.GB,
            "base_price": Decimal("0.020"),
            "currency": "USD",
            "description": "Standard object storage",
            "is_active": True,
            "effective_date": datetime.now(),
        },
        # Azure Products
        {
            "vendor_id": vendors[2].id,
            "sku_code": "VM-D4S-V3",
            "product_name": "Virtual Machine - Standard D4s v3",
            "category": ProductCategory.COMPUTE,
            "billing_unit": BillingUnit.HOUR,
            "base_price": Decimal("0.192"),
            "currency": "USD",
            "description": "4 vCPU, 16 GiB Memory",
            "is_active": True,
            "effective_date": datetime.now(),
        },
        # Alibaba Cloud Products
        {
            "vendor_id": vendors[3].id,
            "sku_code": "ECS-C6-2XLARGE",
            "product_name": "ECS Instance - ecs.c6.2xlarge",
            "category": ProductCategory.COMPUTE,
            "billing_unit": BillingUnit.HOUR,
            "base_price": Decimal("0.45"),
            "currency": "CNY",
            "description": "8 vCPU, 16 GiB Memory",
            "is_active": True,
            "effective_date": datetime.now(),
        },
    ]
    
    skus = []
    for sku_data in skus_data:
        sku = ProductSKU(**sku_data, created_by=admin.id)
        db.add(sku)
        skus.append(sku)
    
    db.commit()
    
    for sku in skus:
        db.refresh(sku)
        print(f"   ✅ {sku.sku_code} - {sku.product_name}")
    
    return skus


def create_customers(db, admin):
    """Create demo customers."""
    print("\n👥 Creating demo customers...")
    
    customers_data = [
        {
            "name": "Demo Corporation",
            "code": "CUST001",
            "customer_type": CustomerType.ENTERPRISE,
            "industry": "Finance",
            "region": "North America",
            "customer_level": CustomerLevel.VIP,
            "credit_limit": Decimal("500000.00"),
            "payment_terms": "Net 30",
            "sales_owner_id": admin.id,
            "account_manager_id": admin.id,
            "status": "Active",
            "risk_level": RiskLevel.LOW,
        },
        {
            "name": "Example Tech Inc",
            "code": "CUST002",
            "customer_type": CustomerType.SMB,
            "industry": "Technology",
            "region": "Europe",
            "customer_level": CustomerLevel.STANDARD,
            "credit_limit": Decimal("100000.00"),
            "payment_terms": "Net 15",
            "sales_owner_id": admin.id,
            "status": "Active",
            "risk_level": RiskLevel.MEDIUM,
        },
        {
            "name": "Sample Retail Co",
            "code": "CUST003",
            "customer_type": CustomerType.SMB,
            "industry": "Retail",
            "region": "Asia",
            "customer_level": CustomerLevel.STANDARD,
            "credit_limit": Decimal("50000.00"),
            "payment_terms": "Net 30",
            "sales_owner_id": admin.id,
            "status": "Active",
            "risk_level": RiskLevel.LOW,
        },
    ]
    
    customers = []
    for customer_data in customers_data:
        customer = Customer(**customer_data, created_by=admin.id)
        db.add(customer)
        customers.append(customer)
    
    db.commit()
    
    for customer in customers:
        db.refresh(customer)
        print(f"   ✅ {customer.code} - {customer.name}")
    
    return customers


def create_contacts(db, customers):
    """Create demo customer contacts."""
    print("\n📇 Creating demo contacts...")
    
    contacts_data = [
        {
            "customer_id": customers[0].id,
            "name": "John Doe",
            "email": "john.doe@democorp.example.com",
            "phone": "+1-555-0100",
            "position": "IT Director",
            "is_primary": True,
        },
        {
            "customer_id": customers[0].id,
            "name": "Sarah Johnson",
            "email": "sarah.johnson@democorp.example.com",
            "phone": "+1-555-0101",
            "position": "CFO",
            "is_primary": False,
        },
        {
            "customer_id": customers[1].id,
            "name": "Jane Smith",
            "email": "jane.smith@exampletech.example.com",
            "phone": "+44-555-0200",
            "position": "CTO",
            "is_primary": True,
        },
        {
            "customer_id": customers[2].id,
            "name": "Li Wei",
            "email": "liwei@sampleretail.example.com",
            "phone": "+86-555-0300",
            "position": "VP Engineering",
            "is_primary": True,
        },
    ]
    
    contacts = []
    for contact_data in contacts_data:
        contact = Contact(**contact_data)
        db.add(contact)
        contacts.append(contact)
    
    db.commit()
    
    for contact in contacts:
        db.refresh(contact)
        print(f"   ✅ {contact.name} - {contact.position}")
    
    return contacts


def create_opportunities(db, customers, admin):
    """Create demo sales opportunities."""
    print("\n🎯 Creating demo opportunities...")
    
    opportunities_data = [
        {
            "customer_id": customers[0].id,
            "opportunity_name": "Cloud Migration Project",
            "opportunity_code": "OPP20260101001",
            "stage": OpportunityStage.PROPOSAL,
            "estimated_amount": Decimal("250000.00"),
            "estimated_margin": Decimal("50000.00"),
            "probability": 70,
            "expected_close_date": datetime.now().date() + timedelta(days=30),
            "sales_owner_id": admin.id,
            "status": "Open",
        },
        {
            "customer_id": customers[1].id,
            "opportunity_name": "Infrastructure Expansion",
            "opportunity_code": "OPP20260102001",
            "stage": OpportunityStage.NEGOTIATION,
            "estimated_amount": Decimal("80000.00"),
            "estimated_margin": Decimal("16000.00"),
            "probability": 85,
            "expected_close_date": datetime.now().date() + timedelta(days=15),
            "sales_owner_id": admin.id,
            "status": "Open",
        },
    ]
    
    opportunities = []
    for opp_data in opportunities_data:
        opp = Opportunity(**opp_data, created_by=admin.id)
        db.add(opp)
        opportunities.append(opp)
    
    db.commit()
    
    for opp in opportunities:
        db.refresh(opp)
        print(f"   ✅ {opp.opportunity_code} - {opp.opportunity_name}")
    
    return opportunities


def create_orders(db, customers, opportunities, skus, admin):
    """Create demo orders with items."""
    print("\n📋 Creating demo orders...")
    
    # Order 1: AWS compute + storage
    order1 = Order(
        order_number="ORD20260201001",
        customer_id=customers[0].id,
        opportunity_id=opportunities[0].id,
        order_type=OrderType.NEW_PURCHASE,
        status=OrderStatus.DELIVERED,
        currency="USD",
        exchange_rate=Decimal("1.0"),
        billing_cycle="Monthly",
        start_date=datetime.now().date(),
        end_date=(datetime.now() + timedelta(days=365)).date(),
        sales_owner_id=admin.id,
        approved_by=admin.id,
        approved_at=datetime.now(),
        created_by=admin.id,
    )
    db.add(order1)
    db.commit()
    db.refresh(order1)
    
    # Order 1 Items
    order1_items = [
        OrderItem(
            order_id=order1.id,
            sku_id=skus[0].id,  # EC2 t3.medium
            quantity=Decimal("730"),  # Hours per month (30 days * 24h)
            unit_price=Decimal("0.0520"),  # 25% markup
            unit_cost=Decimal("0.0416"),
            discount_rate=Decimal("0.0"),
            created_by=admin.id,
        ),
        OrderItem(
            order_id=order1.id,
            sku_id=skus[1].id,  # S3 Storage
            quantity=Decimal("1000"),  # 1000 GB
            unit_price=Decimal("0.0276"),  # 20% markup
            unit_cost=Decimal("0.023"),
            discount_rate=Decimal("0.0"),
            created_by=admin.id,
        ),
        OrderItem(
            order_id=order1.id,
            sku_id=skus[2].id,  # RDS MySQL
            quantity=Decimal("730"),  # Hours per month
            unit_price=Decimal("0.2304"),  # 20% markup
            unit_cost=Decimal("0.192"),
            discount_rate=Decimal("0.0"),
            created_by=admin.id,
        ),
    ]
    
    for item in order1_items:
        # Calculate item amounts
        item.subtotal = item.quantity * item.unit_price * (Decimal("1") - item.discount_rate)
        item.item_cost = item.quantity * item.unit_cost
        item.item_margin = item.subtotal - item.item_cost
        db.add(item)
    
    db.commit()
    
    # Calculate order totals
    order1.total_amount = sum(item.subtotal for item in order1_items)
    order1.cost_amount = sum(item.item_cost for item in order1_items)
    order1.margin_amount = order1.total_amount - order1.cost_amount
    if order1.total_amount > 0:
        order1.margin_rate = order1.margin_amount / order1.total_amount
    db.commit()
    
    print(f"   ✅ {order1.order_number} - ${order1.total_amount:.2f} (Margin: {order1.margin_rate*100:.1f}%)")
    
    # Order 2: GCP compute
    order2 = Order(
        order_number="ORD20260202001",
        customer_id=customers[1].id,
        opportunity_id=opportunities[1].id,
        order_type=OrderType.NEW_PURCHASE,
        status=OrderStatus.APPROVED,
        currency="USD",
        exchange_rate=Decimal("1.0"),
        billing_cycle="Monthly",
        start_date=(datetime.now() + timedelta(days=7)).date(),
        end_date=(datetime.now() + timedelta(days=372)).date(),
        sales_owner_id=admin.id,
        approved_by=admin.id,
        approved_at=datetime.now(),
        created_by=admin.id,
    )
    db.add(order2)
    db.commit()
    db.refresh(order2)
    
    order2_items = [
        OrderItem(
            order_id=order2.id,
            sku_id=skus[3].id,  # GCP n1-standard-4
            quantity=Decimal("730"),
            unit_price=Decimal("0.2280"),  # 20% markup
            unit_cost=Decimal("0.19"),
            discount_rate=Decimal("0.05"),  # 5% volume discount
            created_by=admin.id,
        ),
        OrderItem(
            order_id=order2.id,
            sku_id=skus[4].id,  # GCS Storage
            quantity=Decimal("500"),
            unit_price=Decimal("0.0240"),  # 20% markup
            unit_cost=Decimal("0.020"),
            discount_rate=Decimal("0.0"),
            created_by=admin.id,
        ),
    ]
    
    for item in order2_items:
        item.subtotal = item.quantity * item.unit_price * (Decimal("1") - item.discount_rate)
        item.item_cost = item.quantity * item.unit_cost
        item.item_margin = item.subtotal - item.item_cost
        db.add(item)
    
    db.commit()
    
    order2.total_amount = sum(item.subtotal for item in order2_items)
    order2.cost_amount = sum(item.item_cost for item in order2_items)
    order2.margin_amount = order2.total_amount - order2.cost_amount
    if order2.total_amount > 0:
        order2.margin_rate = order2.margin_amount / order2.total_amount
    db.commit()
    
    print(f"   ✅ {order2.order_number} - ${order2.total_amount:.2f} (Margin: {order2.margin_rate*100:.1f}%)")
    
    return [order1, order2]


def create_pricing_policies(db, vendors, admin):
    """Create demo pricing policies."""
    print("\n💰 Creating demo pricing policies...")
    
    policies_data = [
        {
            "vendor_id": vendors[0].id,
            "policy_name": "VIP Customer Volume Discount",
            "policy_type": PolicyType.DISCOUNT,
            "target_type": "CustomerLevel",
            "target_value": "VIP",
            "discount_rate": Decimal("0.15"),  # 15% discount
            "min_amount": Decimal("50000.00"),
            "effective_date": datetime.now().date(),
            "expiry_date": (datetime.now() + timedelta(days=365)).date(),
            "approval_status": ApprovalStatus.APPROVED,
        },
        {
            "vendor_id": vendors[1].id,
            "policy_name": "Q1 Rebate Program",
            "policy_type": PolicyType.REBATE,
            "target_type": "All",
            "target_value": "*",
            "rebate_rate": Decimal("0.05"),  # 5% rebate
            "min_amount": Decimal("10000.00"),
            "effective_date": datetime.now().date(),
            "expiry_date": (datetime.now() + timedelta(days=90)).date(),
            "approval_status": ApprovalStatus.APPROVED,
        },
    ]
    
    policies = []
    for policy_data in policies_data:
        policy = PricingPolicy(**policy_data, created_by=admin.id)
        db.add(policy)
        policies.append(policy)
    
    db.commit()
    
    for policy in policies:
        db.refresh(policy)
        print(f"   ✅ {policy.policy_name} - {policy.policy_type.value}")
    
    return policies


def print_summary(admin, vendors, skus, customers, contacts, opportunities, orders):
    """Print summary of seeded data."""
    print("\n" + "="*60)
    print("🎉 Demo Data Seeding Complete!")
    print("="*60)
    
    print("\n📊 Summary:")
    print(f"   • Admin User: 1")
    print(f"   • Vendors: {len(vendors)}")
    print(f"   • Product SKUs: {len(skus)}")
    print(f"   • Customers: {len(customers)}")
    print(f"   • Contacts: {len(contacts)}")
    print(f"   • Opportunities: {len(opportunities)}")
    print(f"   • Orders: {len(orders)}")
    
    print("\n🔑 Login Credentials:")
    print(f"   • Email: {admin.email}")
    print(f"   • Password: Test123456")
    
    print("\n🌐 Access URLs:")
    print("   • Frontend: http://localhost:5173 (or configured port)")
    print("   • Backend API: http://localhost:8000")
    print("   • API Docs: http://localhost:8000/docs")
    
    print("\n📝 Next Steps:")
    print("   1. Start the backend: uvicorn app.main:app --reload")
    print("   2. Start the frontend: cd frontend && pnpm dev:antd")
    print("   3. Open http://localhost:5173 and login")
    print("   4. Explore vendors, customers, and orders")
    
    print("\n⚠️  Note: This is demo data for testing purposes only!")
    print("="*60 + "\n")


def main():
    """Main seeding function."""
    print("="*60)
    print("🌱 OMP Platform - Demo Data Seeder")
    print("="*60)
    print("\n⚠️  WARNING: This will delete all existing data!")
    print("   Only use in development environments.\n")
    
    # Confirm before proceeding
    response = input("Continue? (yes/no): ")
    if response.lower() != "yes":
        print("❌ Seeding cancelled.")
        return
    
    db = SessionLocal()
    
    try:
        # Clear existing data
        clear_demo_data(db)
        
        # Create demo data
        admin = create_admin_user(db)
        vendors = create_vendors(db, admin)
        skus = create_product_skus(db, vendors, admin)
        customers = create_customers(db, admin)
        contacts = create_contacts(db, customers)
        opportunities = create_opportunities(db, customers, admin)
        orders = create_orders(db, customers, opportunities, skus, admin)
        policies = create_pricing_policies(db, vendors, admin)
        
        # Print summary
        print_summary(admin, vendors, skus, customers, contacts, opportunities, orders)
        
    except Exception as e:
        print(f"\n❌ Error seeding demo data: {e}")
        print(f"   Error type: {type(e).__name__}")
        import traceback
        traceback.print_exc()
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
