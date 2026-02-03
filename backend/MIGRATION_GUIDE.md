# Database Migration Guide

## Overview

All database models have been created for the OMP system. This guide explains how to set up your environment and apply the migrations.

## What Was Created

### Models Created (18 tables)

#### Core Tables
1. **users** - User authentication and authorization
2. **vendors** - Cloud vendors (AWS, GCP, Azure, etc.)
3. **product_skus** - Vendor product catalog with pricing
4. **pricing_policies** - Special discounts and pricing rules

#### Customer & CRM
5. **customers** - Customer organizations
6. **contacts** - Contact persons within customers
7. **opportunities** - Sales pipeline tracking

#### Orders & Resources
8. **orders** - Customer purchase orders
9. **order_items** - Order line items
10. **resources** - Cloud resource inventory (VMs, storage, etc.)
11. **resource_tags** - Resource categorization tags

#### Billing & Finance
12. **vendor_bills** - Bills from vendors (costs)
13. **customer_bills** - Bills to customers (revenue)
14. **reconciliations** - Cost reconciliation records
15. **account_receivables** - Money owed by customers
16. **payments** - Customer payments received
17. **invoices** - Formal invoices issued

### Enums Created

- VendorType, CooperationLevel
- CustomerType, CustomerLevel, RiskLevel
- OpportunityStage
- OrderType, OrderStatus
- BillStatus, PaymentStatus, ReconciliationStatus
- ResourceStatus
- ProductCategory, BillingUnit
- PolicyType, ApprovalStatus

## Setup Instructions

### Step 1: Create Virtual Environment

```bash
cd /Users/cherishchen/code/OMP-Project/backend

# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # On macOS/Linux
# OR
venv\Scripts\activate  # On Windows
```

### Step 2: Install Dependencies

```bash
# Install all Python packages
pip install -r requirements.txt

# Verify alembic is installed
alembic --version
```

### Step 3: Configure Database

Create a `.env` file in the backend directory:

```bash
cp .env.example .env
```

Edit `.env` and set your database connection:

```env
DATABASE_URL=postgresql://postgres:password@localhost:5432/omp_db
SECRET_KEY=your-secret-key-here-change-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=30
ALGORITHM=HS256

PROJECT_NAME=OMP
VERSION=1.0.0
API_V1_PREFIX=/api/v1
DEBUG=True
BACKEND_CORS_ORIGINS=["http://localhost:3000","http://localhost:5666"]

FIRST_SUPERUSER_EMAIL=admin@omp.com
FIRST_SUPERUSER_PASSWORD=changeme123
```

### Step 4: Create Database

```bash
# Connect to PostgreSQL
psql -U postgres

# Create database
CREATE DATABASE omp_db;

# Exit psql
\q
```

### Step 5: Generate Migration

```bash
# Generate migration from models
alembic revision --autogenerate -m "Create core business tables"

# This will create a file like:
# alembic/versions/xxxxx_create_core_business_tables.py
```

### Step 6: Review Migration

Open the generated migration file in `alembic/versions/` and verify:

- All tables are included
- Foreign keys are correct
- Indexes are created
- Constraints are applied
- Enum types are created (for PostgreSQL)

### Step 7: Apply Migration

```bash
# Apply the migration
alembic upgrade head

# Verify tables were created
psql -U postgres -d omp_db -c "\dt"
```

### Step 8: Verify Schema

```bash
# Check a specific table
psql -U postgres -d omp_db -c "\d vendors"

# Check all foreign keys
psql -U postgres -d omp_db -c "SELECT
    tc.table_name, 
    kcu.column_name,
    ccu.table_name AS foreign_table_name,
    ccu.column_name AS foreign_column_name 
FROM information_schema.table_constraints AS tc 
JOIN information_schema.key_column_usage AS kcu
  ON tc.constraint_name = kcu.constraint_name
JOIN information_schema.constraint_column_usage AS ccu
  ON ccu.constraint_name = tc.constraint_name
WHERE tc.constraint_type = 'FOREIGN KEY';"
```

## Expected Schema Summary

### Table Relationships

```
users
├── created_by/updated_by → multiple tables
├── sales_owner → customers, opportunities, orders
├── account_manager → customers
└── approved_by → orders, pricing_policies

vendors
├── product_skus
├── pricing_policies
├── vendor_bills
└── resources

customers
├── contacts
├── opportunities
├── orders
├── customer_bills
├── account_receivables
├── payments
├── invoices
└── resources

opportunities
└── orders

orders
├── order_items → product_skus
├── resources
└── customer_bills

resources
├── resource_tags
└── vendor_bills

customer_bills
└── payments

account_receivables
├── order
├── invoice
└── payments

invoices
└── account_receivables
```

### Key Indexes

- All foreign keys are indexed
- Unique constraints on codes (vendor.code, customer.code, etc.)
- Unique constraints on order_number, bill_number, invoice_number
- Composite indexes on frequently queried combinations
- Indexes on status fields for filtering
- Indexes on date fields for range queries

## Troubleshooting

### Issue: "No module named 'alembic'"

Solution:
```bash
# Make sure you're in the virtual environment
which python  # Should show path to venv/bin/python

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: "Can't connect to database"

Solution:
```bash
# Check PostgreSQL is running
psql --version
pg_ctl status

# Test connection
psql -U postgres -d omp_db

# Verify DATABASE_URL in .env
cat .env | grep DATABASE_URL
```

### Issue: "Target database is not up to date"

Solution:
```bash
# Check current migration version
alembic current

# See all available versions
alembic history

# Upgrade to latest
alembic upgrade head
```

### Issue: "Constraint violation" or "Foreign key error"

Solution:
```bash
# Drop all tables and recreate (CAUTION: destroys data)
alembic downgrade base
alembic upgrade head
```

## Next Steps

After migration is applied:

1. **Test the schema** - Run the test fixtures to create sample data
2. **Implement API endpoints** - Start with Vendor module
3. **Add data validation** - Pydantic schemas are already created
4. **Write tests** - Use the test fixtures in tests/fixtures.py
5. **Set up seed data** - Create initial vendors, users, etc.

## Useful Commands

```bash
# Show current migration version
alembic current

# Show migration history
alembic history --verbose

# Upgrade one version
alembic upgrade +1

# Downgrade one version
alembic downgrade -1

# Go to specific version
alembic upgrade <revision_id>

# Generate SQL without applying
alembic upgrade head --sql

# Create empty migration
alembic revision -m "Add custom changes"
```

## Migration Best Practices

1. **Always review autogenerated migrations** - Check for:
   - Missing indexes
   - Incorrect column types
   - Missing constraints
   - Data migration needs

2. **Test migrations both ways**:
   ```bash
   alembic upgrade head   # Apply
   alembic downgrade -1   # Rollback
   alembic upgrade head   # Reapply
   ```

3. **Backup before production migrations**:
   ```bash
   pg_dump -U postgres omp_db > backup_$(date +%Y%m%d).sql
   ```

4. **Never edit applied migrations** - Create new ones instead

5. **Keep migrations small and focused** - One logical change per migration

## Complete Setup Script

Here's a complete script to set up everything:

```bash
#!/bin/bash
# setup_database.sh

set -e  # Exit on error

echo "Step 1: Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

echo "Step 2: Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo "Step 3: Creating database..."
createdb omp_db || echo "Database might already exist"

echo "Step 4: Generating migration..."
alembic revision --autogenerate -m "Create core business tables"

echo "Step 5: Applying migration..."
alembic upgrade head

echo "Setup complete! Database schema is ready."
echo "Next: Run 'python -m pytest' to test the setup"
```

Make it executable:
```bash
chmod +x setup_database.sh
./setup_database.sh
```
