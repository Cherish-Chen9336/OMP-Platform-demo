

# OMP Database Schema Documentation

## Overview

This document provides comprehensive documentation for the Operation Management Platform (OMP) database schema. The schema is designed to support cloud service reselling operations including vendor management, customer management, order processing, resource tracking, billing, and financial management.

## Table of Contents

1. [Entity Relationship Diagram](#entity-relationship-diagram)
2. [Core Modules](#core-modules)
3. [Table Descriptions](#table-descriptions)
4. [Relationships](#relationships)
5. [Indexes and Performance](#indexes-and-performance)
6. [Common Queries](#common-queries)
7. [Data Flow](#data-flow)

---

## Entity Relationship Diagram

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Core System                              │
│                                                                  │
│  ┌──────────┐                                                   │
│  │  Users   │──────┐ (manages)                                 │
│  └──────────┘      │                                            │
│                     ↓                                            │
└─────────────────────┼────────────────────────────────────────────┘
                      │
         ┌────────────┼────────────┐
         │            │            │
┌────────▼─────┐  ┌──▼──────────┐ ┌▼──────────────┐
│   Vendors    │  │  Customers  │ │ Opportunities │
│  Module      │  │   Module    │ │    Module     │
│              │  │             │ │               │
│ • vendors    │  │ • customers │ │ • opportunities│
│ • skus       │  │ • contacts  │ │               │
│ • policies   │  │             │ │               │
└───────┬──────┘  └──────┬──────┘ └────────┬──────┘
        │                │                  │
        │                └──────────┬───────┘
        │                           │
        │                      ┌────▼─────┐
        │                      │  Orders  │
        └──────────────────────│  Module  │
                               │          │
                               │ • orders │
                               │ • items  │
                               └────┬─────┘
                                    │
                   ┌────────────────┼────────────────┐
                   │                │                │
              ┌────▼──────┐   ┌────▼────────┐  ┌───▼──────┐
              │ Resources │   │   Billing   │  │ Finance  │
              │  Module   │   │   Module    │  │  Module  │
              │           │   │             │  │          │
              │• resources│   │• vendor_bills│ │• AR      │
              │• tags     │   │• cust_bills │  │• payments│
              └───────────┘   │• reconcile  │  │• invoices│
                              └─────────────┘  └──────────┘
```

### Detailed Entity Relationships

```
users (1) ──────┬── (sales_owner) ──> (N) customers
                ├── (sales_owner) ──> (N) opportunities
                ├── (sales_owner) ──> (N) orders
                ├── (created_by) ──> (N) [all tables]
                └── (updated_by) ──> (N) [all tables]

vendors (1) ────┬── (has) ───────> (N) product_skus
                ├── (has) ───────> (N) pricing_policies
                ├── (has) ───────> (N) vendor_bills
                └── (hosts) ─────> (N) resources

customers (1) ──┬── (has) ───────> (N) contacts
                ├── (has) ───────> (N) opportunities
                ├── (places) ────> (N) orders
                ├── (receives) ──> (N) customer_bills
                ├── (makes) ─────> (N) payments
                ├── (owes) ──────> (N) account_receivables
                ├── (receives) ──> (N) invoices
                └── (owns) ──────> (N) resources

opportunities (1) ──> (can become) ──> (N) orders

orders (1) ─────┬── (contains) ──> (N) order_items
                ├── (provisions) > (N) resources
                └── (generates) ─> (N) customer_bills

product_skus (1) ──> (purchased in) ──> (N) order_items

resources (1) ──┬── (tagged with) ──> (N) resource_tags
                └── (billed in) ───> (N) vendor_bills

customer_bills (1) ──> (paid by) ──> (N) payments

account_receivables (1) ──> (paid by) ──> (N) payments

invoices (1) ──> (creates) ──> (N) account_receivables
```

---

## Core Modules

### 1. User & Authentication Module
- **Tables**: `users`
- **Purpose**: User authentication, authorization, and ownership tracking
- **Key Features**: JWT-based auth, role-based access control, audit tracking

### 2. Vendor Management Module
- **Tables**: `vendors`, `product_skus`, `pricing_policies`
- **Purpose**: Manage cloud vendors and their product catalogs
- **Key Features**: Multi-vendor support, dynamic pricing, API integration

### 3. Customer & CRM Module
- **Tables**: `customers`, `contacts`, `opportunities`
- **Purpose**: Customer relationship management and sales pipeline
- **Key Features**: Customer segmentation, sales tracking, credit management

### 4. Order Management Module
- **Tables**: `orders`, `order_items`
- **Purpose**: Process customer orders with multi-item support
- **Key Features**: Margin calculation, approval workflows, multi-currency

### 5. Resource Management Module
- **Tables**: `resources`, `resource_tags`
- **Purpose**: Track cloud resources allocated to customers
- **Key Features**: Resource tagging, cost allocation, lifecycle tracking

### 6. Billing Module
- **Tables**: `vendor_bills`, `customer_bills`, `reconciliations`
- **Purpose**: Manage vendor costs and customer billing
- **Key Features**: Cost reconciliation, billing automation, discrepancy detection

### 7. Finance Module
- **Tables**: `account_receivables`, `payments`, `invoices`
- **Purpose**: Financial management and payment tracking
- **Key Features**: AR/AP management, payment allocation, invoice generation

---

## Table Descriptions

### Users Table

```sql
users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(50) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    is_superuser BOOLEAN DEFAULT FALSE,
    role VARCHAR(20),  -- Admin, Sales, Finance, Viewer
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL,
    INDEX idx_users_email (email),
    INDEX idx_users_username (username),
    INDEX idx_users_active (is_active)
)
```

**Purpose**: Authentication and user management
**Relationships**: 
- Owns/manages customers, opportunities, orders
- Created/updated by tracking on all tables

---

### Vendors Table

```sql
vendors (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    code VARCHAR(6) UNIQUE NOT NULL,  -- e.g., AWS001
    vendor_type VARCHAR(10),  -- IaaS, PaaS, SaaS
    cooperation_level VARCHAR(20),  -- Silver, Gold, Platinum
    contact_name VARCHAR(100),
    contact_email VARCHAR(255) NOT NULL,
    contact_phone VARCHAR(50),
    api_enabled BOOLEAN DEFAULT FALSE,
    api_base_url VARCHAR(255),
    api_key_encrypted TEXT,
    settlement_currency VARCHAR(3) DEFAULT 'USD',
    payment_terms VARCHAR(100),
    contract_start_date DATE,
    contract_end_date DATE,
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    created_by INTEGER REFERENCES users(id),
    updated_by INTEGER REFERENCES users(id),
    is_deleted BOOLEAN DEFAULT FALSE,
    deleted_at TIMESTAMP,
    INDEX idx_vendors_code (code),
    INDEX idx_vendors_type_status (vendor_type, status),
    CHECK (code ~ '^[A-Z]{3}[0-9]{3}$'),
    CHECK (status IN ('active', 'inactive'))
)
```

**Purpose**: Cloud vendor management (AWS, GCP, Azure, etc.)
**Key Fields**:
- `code`: Unique 6-char identifier (e.g., AWS001)
- `api_enabled`: Whether API integration is active
- `cooperation_level`: Partnership tier affects pricing

**Business Rules**:
- Code must be exactly 6 characters
- Active vendors can provision resources
- API credentials are encrypted at rest

---

### Product SKUs Table

```sql
product_skus (
    id SERIAL PRIMARY KEY,
    vendor_id INTEGER REFERENCES vendors(id) ON DELETE CASCADE,
    sku_code VARCHAR(100) NOT NULL,
    product_name VARCHAR(255) NOT NULL,
    category VARCHAR(20),  -- Compute, Storage, Network, etc.
    billing_unit VARCHAR(20),  -- Hour, Month, GB, TB, etc.
    base_price DECIMAL(15,4) NOT NULL,
    currency VARCHAR(3) DEFAULT 'USD',
    description TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    effective_date DATE,
    expiry_date DATE,
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    UNIQUE (vendor_id, sku_code),
    INDEX idx_skus_vendor (vendor_id),
    INDEX idx_skus_category (category, is_active),
    CHECK (base_price >= 0)
)
```

**Purpose**: Vendor product catalog with base pricing
**Key Fields**:
- `sku_code`: Vendor's product identifier
- `base_price`: Vendor's list price (before discounts)
- `billing_unit`: How the product is billed

**Business Rules**:
- SKU code must be unique per vendor
- Base price cannot be negative
- Effective/expiry dates control pricing validity

---

### Pricing Policies Table

```sql
pricing_policies (
    id SERIAL PRIMARY KEY,
    vendor_id INTEGER REFERENCES vendors(id),
    policy_name VARCHAR(255) NOT NULL,
    policy_type VARCHAR(20),  -- Discount, Rebate, SpecialPrice
    target_type VARCHAR(50),  -- CustomerLevel, Region, Industry
    target_value VARCHAR(100),  -- VIP, Finance, etc.
    discount_rate DECIMAL(5,4),  -- 0.1000 = 10%
    rebate_rate DECIMAL(5,4),
    min_amount DECIMAL(15,2),
    effective_date DATE NOT NULL,
    expiry_date DATE,
    approval_status VARCHAR(20),
    approved_by INTEGER REFERENCES users(id),
    approved_at TIMESTAMP,
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    INDEX idx_policies_vendor (vendor_id, approval_status),
    INDEX idx_policies_dates (effective_date, expiry_date),
    CHECK (discount_rate IS NULL OR (discount_rate >= 0 AND discount_rate <= 1)),
    CHECK (rebate_rate IS NULL OR (rebate_rate >= 0 AND rebate_rate <= 1))
)
```

**Purpose**: Special pricing rules and discounts
**Key Fields**:
- `target_type/value`: Conditions for policy to apply
- `discount_rate`: Immediate price reduction
- `rebate_rate`: Cash back after billing

**Business Rules**:
- Policies require approval
- Only active in date range
- Can target customers, regions, industries

---

### Customers Table

```sql
customers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    code VARCHAR(10) UNIQUE NOT NULL,  -- e.g., CUST001
    customer_type VARCHAR(20),  -- Enterprise, SMB, Individual
    industry VARCHAR(100),
    region VARCHAR(100),
    customer_level VARCHAR(20),  -- Standard, VIP, Strategic
    risk_level VARCHAR(20),  -- Low, Medium, High
    credit_limit DECIMAL(15,2),
    payment_terms VARCHAR(100) DEFAULT 'Net 30',
    sales_owner_id INTEGER REFERENCES users(id) NOT NULL,
    account_manager_id INTEGER REFERENCES users(id),
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    created_by INTEGER,
    updated_by INTEGER,
    is_deleted BOOLEAN DEFAULT FALSE,
    INDEX idx_customers_code (code),
    INDEX idx_customers_owner (sales_owner_id),
    INDEX idx_customers_type_level (customer_type, customer_level),
    CHECK (status IN ('active', 'inactive', 'suspended'))
)
```

**Purpose**: Customer organization management
**Key Fields**:
- `customer_level`: Affects pricing (VIP gets discounts)
- `risk_level`: Affects credit terms
- `sales_owner_id`: Responsible sales rep

**Business Rules**:
- Each customer has unique code
- Credit limit enforced before orders
- High risk requires prepayment

---

### Contacts Table

```sql
contacts (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL,
    phone VARCHAR(50),
    position VARCHAR(100),
    is_primary BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    UNIQUE (customer_id, email),
    INDEX idx_contacts_customer (customer_id),
    INDEX idx_contacts_email (email)
)
```

**Purpose**: Contact persons within customer organizations
**Key Fields**:
- `is_primary`: Main point of contact
- `position`: Role (CTO, Procurement, etc.)

---

### Opportunities Table

```sql
opportunities (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(id),
    sales_owner_id INTEGER REFERENCES users(id),
    opportunity_name VARCHAR(255) NOT NULL,
    opportunity_code VARCHAR(20) UNIQUE NOT NULL,
    stage VARCHAR(20),  -- Lead, Proposal, Quote, Negotiation, Won, Lost
    probability INTEGER DEFAULT 0,  -- 0-100%
    estimated_amount DECIMAL(15,2) NOT NULL,
    estimated_margin DECIMAL(15,2),
    expected_close_date DATE,
    closed_at TIMESTAMP,
    status VARCHAR(20) DEFAULT 'Open',  -- Open, Won, Lost
    lost_reason TEXT,
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    INDEX idx_opps_customer (customer_id, stage),
    INDEX idx_opps_owner (sales_owner_id, status),
    CHECK (probability >= 0 AND probability <= 100),
    CHECK (status IN ('Open', 'Won', 'Lost'))
)
```

**Purpose**: Sales pipeline tracking
**Key Fields**:
- `stage`: Current position in sales funnel
- `probability`: Likelihood of closing
- `lost_reason`: Why deal was lost (for analysis)

---

### Orders Table

```sql
orders (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(id),
    opportunity_id INTEGER REFERENCES opportunities(id),
    sales_owner_id INTEGER REFERENCES users(id),
    order_number VARCHAR(20) UNIQUE NOT NULL,
    order_type VARCHAR(20),  -- NewPurchase, Renewal, Upgrade, etc.
    status VARCHAR(20),  -- Draft, PendingApproval, Approved, etc.
    total_amount DECIMAL(15,2) DEFAULT 0,
    cost_amount DECIMAL(15,2) DEFAULT 0,
    margin_amount DECIMAL(15,2) DEFAULT 0,
    margin_rate DECIMAL(5,4) DEFAULT 0,
    currency VARCHAR(3) DEFAULT 'USD',
    exchange_rate DECIMAL(10,6) DEFAULT 1,
    billing_cycle VARCHAR(20),  -- Monthly, Quarterly, Yearly, OneTime
    start_date DATE,
    end_date DATE,
    approved_by INTEGER REFERENCES users(id),
    approved_at TIMESTAMP,
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    INDEX idx_orders_number (order_number),
    INDEX idx_orders_customer (customer_id, status),
    INDEX idx_orders_dates (start_date, end_date),
    CHECK (total_amount >= 0),
    CHECK (billing_cycle IN ('Monthly', 'Quarterly', 'Yearly', 'OneTime'))
)
```

**Purpose**: Customer purchase orders
**Key Fields**:
- `margin_amount`: Profit (revenue - cost)
- `margin_rate`: Profit percentage
- `billing_cycle`: How often to bill

**Calculated Fields**:
- `total_amount`: Sum of order items
- `margin_rate`: margin_amount / total_amount

---

### Order Items Table

```sql
order_items (
    id SERIAL PRIMARY KEY,
    order_id INTEGER REFERENCES orders(id) ON DELETE CASCADE,
    sku_id INTEGER REFERENCES product_skus(id),
    quantity DECIMAL(15,4) NOT NULL,
    unit_price DECIMAL(15,4) NOT NULL,
    unit_cost DECIMAL(15,4) NOT NULL,
    discount_rate DECIMAL(5,4) DEFAULT 0,
    subtotal DECIMAL(15,2) NOT NULL,
    item_cost DECIMAL(15,2) NOT NULL,
    item_margin DECIMAL(15,2) NOT NULL,
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    INDEX idx_order_items (order_id, sku_id),
    CHECK (quantity > 0),
    CHECK (discount_rate >= 0 AND discount_rate <= 1)
)
```

**Purpose**: Line items within orders
**Key Fields**:
- `unit_price`: What we charge customer
- `unit_cost`: What vendor charges us
- `discount_rate`: Applied discount

**Calculated**:
- `subtotal`: quantity * unit_price * (1 - discount_rate)
- `item_cost`: quantity * unit_cost
- `item_margin`: subtotal - item_cost

---

### Resources Table

```sql
resources (
    id SERIAL PRIMARY KEY,
    vendor_id INTEGER REFERENCES vendors(id),
    vendor_account_id VARCHAR(100) NOT NULL,
    resource_id VARCHAR(255) NOT NULL,
    resource_type VARCHAR(100),  -- Instance, Storage, Database, etc.
    resource_name VARCHAR(255),
    region VARCHAR(100) NOT NULL,
    customer_id INTEGER REFERENCES customers(id),
    order_id INTEGER REFERENCES orders(id),
    project_code VARCHAR(100),
    status VARCHAR(20),  -- Running, Stopped, Terminated
    provisioned_at TIMESTAMP,
    terminated_at TIMESTAMP,
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    UNIQUE (vendor_id, vendor_account_id, resource_id),
    INDEX idx_resources_customer (customer_id, status),
    INDEX idx_resources_project (project_code)
)
```

**Purpose**: Cloud resource inventory tracking
**Key Fields**:
- `resource_id`: Vendor's identifier
- `project_code`: For cost allocation
- `status`: Lifecycle state

**Business Rules**:
- Resource ID must be unique per vendor/account
- Running resources generate costs
- Tags enable flexible categorization

---

### Resource Tags Table

```sql
resource_tags (
    id SERIAL PRIMARY KEY,
    resource_id INTEGER REFERENCES resources(id) ON DELETE CASCADE,
    tag_key VARCHAR(128) NOT NULL,
    tag_value VARCHAR(256) NOT NULL,
    created_at TIMESTAMP,
    UNIQUE (resource_id, tag_key),
    INDEX idx_tags_key_value (tag_key, tag_value)
)
```

**Purpose**: Flexible resource categorization
**Common Tags**:
- Environment: Production, Staging, Dev
- Department: Engineering, Sales, Marketing
- CostCenter: CC1001, CC1002
- Owner: team@company.com

---

### Vendor Bills Table

```sql
vendor_bills (
    id SERIAL PRIMARY KEY,
    vendor_id INTEGER REFERENCES vendors(id),
    bill_month VARCHAR(7) NOT NULL,  -- YYYY-MM
    vendor_account_id VARCHAR(100) NOT NULL,
    resource_id INTEGER REFERENCES resources(id),
    amount DECIMAL(15,2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'USD',
    billing_item TEXT NOT NULL,
    usage_quantity DECIMAL(15,4),
    usage_unit VARCHAR(50),
    vendor_bill_id VARCHAR(255),
    imported_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP,
    INDEX idx_vendor_bills (vendor_id, bill_month),
    INDEX idx_vendor_bills_resource (resource_id),
    CHECK (amount >= 0)
)
```

**Purpose**: Costs from vendors
**Key Fields**:
- `bill_month`: YYYY-MM format
- `billing_item`: Description of charge
- `imported_at`: When data was imported

**Usage**: Import monthly from vendor APIs

---

### Customer Bills Table

```sql
customer_bills (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(id),
    order_id INTEGER REFERENCES orders(id),
    bill_number VARCHAR(20) UNIQUE NOT NULL,
    bill_month VARCHAR(7) NOT NULL,
    total_amount DECIMAL(15,2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'USD',
    status VARCHAR(20),  -- Draft, Confirmed, Sent, Paid
    confirmed_at TIMESTAMP,
    sent_at TIMESTAMP,
    due_date TIMESTAMP,
    paid_at TIMESTAMP,
    created_at TIMESTAMP,
    INDEX idx_customer_bills (customer_id, bill_month),
    INDEX idx_customer_bills_status (status),
    CHECK (amount >= 0)
)
```

**Purpose**: Bills sent to customers
**Key Fields**:
- `bill_number`: Unique identifier
- `status`: Tracks lifecycle
- `due_date`: Payment deadline

---

### Reconciliations Table

```sql
reconciliations (
    id SERIAL PRIMARY KEY,
    bill_month VARCHAR(7) NOT NULL,
    customer_id INTEGER REFERENCES customers(id),
    vendor_id INTEGER REFERENCES vendors(id),
    expected_amount DECIMAL(15,2) NOT NULL,
    actual_amount DECIMAL(15,2) NOT NULL,
    difference DECIMAL(15,2) NOT NULL,
    difference_percentage DECIMAL(5,2),
    currency VARCHAR(3) DEFAULT 'USD',
    status VARCHAR(20),  -- Pending, Matched, Mismatch, Resolved
    notes TEXT,
    resolved_by INTEGER REFERENCES users(id),
    resolved_at TIMESTAMP,
    created_at TIMESTAMP,
    INDEX idx_recon_month (bill_month, status),
    INDEX idx_recon_customer (customer_id, bill_month)
)
```

**Purpose**: Compare expected vs. actual costs
**Key Fields**:
- `difference`: actual - expected
- `difference_percentage`: For threshold checks
- `status`: Matched if within tolerance

---

### Account Receivables Table

```sql
account_receivables (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(id),
    order_id INTEGER REFERENCES orders(id),
    invoice_id INTEGER REFERENCES invoices(id),
    amount DECIMAL(15,2) NOT NULL,
    paid_amount DECIMAL(15,2) DEFAULT 0,
    outstanding_amount DECIMAL(15,2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'USD',
    due_date DATE NOT NULL,
    status VARCHAR(20),  -- Pending, PartialPaid, Paid, Overdue, WrittenOff
    created_at TIMESTAMP,
    INDEX idx_ar_customer (customer_id, status),
    INDEX idx_ar_due_date (due_date, status),
    CHECK (paid_amount <= amount)
)
```

**Purpose**: Money owed by customers
**Key Fields**:
- `outstanding_amount`: amount - paid_amount
- `due_date`: Payment deadline
- `status`: Payment collection state

---

### Payments Table

```sql
payments (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(id),
    ar_id INTEGER REFERENCES account_receivables(id),
    customer_bill_id INTEGER REFERENCES customer_bills(id),
    payment_method VARCHAR(50),  -- BankTransfer, Check, Cash, etc.
    amount DECIMAL(15,2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'USD',
    payment_date DATE NOT NULL,
    reference_number VARCHAR(100),
    notes TEXT,
    created_at TIMESTAMP,
    INDEX idx_payments_customer (customer_id, payment_date),
    CHECK (amount > 0)
)
```

**Purpose**: Customer payments received
**Key Fields**:
- `reference_number`: Bank/transaction reference
- `payment_date`: When received
- Can allocate to specific AR

---

### Invoices Table

```sql
invoices (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(id),
    invoice_number VARCHAR(20) UNIQUE NOT NULL,
    invoice_type VARCHAR(20),  -- VAT, Standard, Proforma, Credit
    subtotal_amount DECIMAL(15,2) NOT NULL,
    tax_amount DECIMAL(15,2) DEFAULT 0,
    total_amount DECIMAL(15,2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'USD',
    tax_rate DECIMAL(5,4),
    tax_id VARCHAR(100),
    status VARCHAR(20),  -- Draft, Sent, Paid, Cancelled
    issue_date DATE NOT NULL,
    due_date DATE,
    paid_date DATE,
    notes TEXT,
    created_at TIMESTAMP,
    INDEX idx_invoices_customer (customer_id, issue_date),
    CHECK (total_amount = subtotal_amount + tax_amount)
)
```

**Purpose**: Formal invoices with tax
**Key Fields**:
- `tax_rate`: VAT/sales tax percentage
- `tax_id`: Customer's tax number
- More formal than customer_bills

---

## Relationships

### Key Foreign Key Relationships

```sql
-- User relationships (ownership/tracking)
customers.sales_owner_id → users.id
opportunities.sales_owner_id → users.id
orders.sales_owner_id → users.id
[all_tables].created_by → users.id
[all_tables].updated_by → users.id

-- Vendor to products
product_skus.vendor_id → vendors.id (CASCADE)
pricing_policies.vendor_id → vendors.id (CASCADE)

-- Customer relationships
contacts.customer_id → customers.id (CASCADE)
opportunities.customer_id → customers.id (CASCADE)
orders.customer_id → customers.id (RESTRICT)

-- Order flow
orders.opportunity_id → opportunities.id (SET NULL)
order_items.order_id → orders.id (CASCADE)
order_items.sku_id → product_skus.id (RESTRICT)

-- Resources
resources.vendor_id → vendors.id (RESTRICT)
resources.customer_id → customers.id (RESTRICT)
resources.order_id → orders.id (SET NULL)
resource_tags.resource_id → resources.id (CASCADE)

-- Billing
vendor_bills.vendor_id → vendors.id (RESTRICT)
vendor_bills.resource_id → resources.id (SET NULL)
customer_bills.customer_id → customers.id (RESTRICT)
customer_bills.order_id → orders.id (SET NULL)

-- Finance
account_receivables.customer_id → customers.id (RESTRICT)
payments.customer_id → customers.id (RESTRICT)
payments.ar_id → account_receivables.id (SET NULL)
invoices.customer_id → customers.id (RESTRICT)
```

### Cascade Rules

- **CASCADE**: Delete children when parent deleted
  - contacts when customer deleted
  - order_items when order deleted
  - resource_tags when resource deleted

- **RESTRICT**: Prevent deletion if children exist
  - Can't delete customer with orders
  - Can't delete vendor with resources

- **SET NULL**: Keep children, clear reference
  - Orders remain if opportunity deleted
  - Resources remain if order deleted

---

## Indexes and Performance

### Primary Indexes

Every table has:
- Primary key index on `id`
- Index on `created_at` (for sorting)
- Index on `is_deleted` (for soft delete filtering)

### Foreign Key Indexes

All foreign keys are indexed for:
- Fast joins
- Referential integrity checks
- Delete performance

### Unique Indexes

```sql
-- Business identifiers
vendors.code (unique)
customers.code (unique)
orders.order_number (unique)
customer_bills.bill_number (unique)
invoices.invoice_number (unique)

-- Composite unique
(product_skus.vendor_id, product_skus.sku_code)
(contacts.customer_id, contacts.email)
(resources.vendor_id, resources.vendor_account_id, resources.resource_id)
(resource_tags.resource_id, resource_tags.tag_key)
```

### Composite Indexes

Optimized for common query patterns:

```sql
-- Customer queries
(customers.customer_type, customers.customer_level)
(customers.industry, customers.region)

-- Order queries
(orders.customer_id, orders.status)
(orders.start_date, orders.end_date)
(order_items.order_id, order_items.sku_id)

-- Resource queries
(resources.customer_id, resources.status)
(resources.vendor_id, resources.vendor_account_id)
(resource_tags.tag_key, resource_tags.tag_value)

-- Billing queries
(vendor_bills.vendor_id, vendor_bills.bill_month)
(customer_bills.customer_id, customer_bills.bill_month)
(reconciliations.bill_month, reconciliations.status)

-- Finance queries
(account_receivables.customer_id, account_receivables.status)
(account_receivables.due_date, account_receivables.status)
(payments.customer_id, payments.payment_date)
```

---

## Common Queries

### 1. Get Customer's Active Orders

```sql
SELECT o.*, c.name as customer_name
FROM orders o
JOIN customers c ON o.customer_id = c.id
WHERE c.code = 'CUST001'
  AND o.status IN ('Approved', 'InDelivery', 'Delivered')
  AND o.is_deleted = FALSE
ORDER BY o.created_at DESC;
```

### 2. Calculate Monthly Revenue

```sql
SELECT 
    DATE_TRUNC('month', created_at) as month,
    SUM(total_amount) as revenue,
    SUM(cost_amount) as cost,
    SUM(margin_amount) as profit,
    AVG(margin_rate) as avg_margin_rate
FROM orders
WHERE status = 'Settled'
  AND created_at >= '2026-01-01'
GROUP BY DATE_TRUNC('month', created_at)
ORDER BY month;
```

### 3. Find Overdue ARs

```sql
SELECT ar.*, c.name, c.code
FROM account_receivables ar
JOIN customers c ON ar.customer_id = c.id
WHERE ar.status IN ('Pending', 'PartialPaid')
  AND ar.due_date < CURRENT_DATE
  AND ar.is_deleted = FALSE
ORDER BY ar.due_date, ar.outstanding_amount DESC;
```

### 4. Cost Reconciliation Report

```sql
SELECT 
    r.bill_month,
    c.name as customer_name,
    v.name as vendor_name,
    r.expected_amount,
    r.actual_amount,
    r.difference,
    r.difference_percentage,
    r.status
FROM reconciliations r
JOIN customers c ON r.customer_id = c.id
JOIN vendors v ON r.vendor_id = v.id
WHERE r.bill_month = '2026-02'
  AND ABS(r.difference_percentage) > 5  -- > 5% difference
ORDER BY ABS(r.difference) DESC;
```

### 5. Resource Utilization by Customer

```sql
SELECT 
    c.code,
    c.name,
    r.resource_type,
    COUNT(*) as resource_count,
    SUM(CASE WHEN r.status = 'Running' THEN 1 ELSE 0 END) as running,
    SUM(CASE WHEN r.status = 'Stopped' THEN 1 ELSE 0 END) as stopped
FROM resources r
JOIN customers c ON r.customer_id = c.id
WHERE r.is_deleted = FALSE
GROUP BY c.code, c.name, r.resource_type
ORDER BY c.name, r.resource_type;
```

### 6. Sales Pipeline by Stage

```sql
SELECT 
    stage,
    COUNT(*) as count,
    SUM(estimated_amount) as total_value,
    AVG(probability) as avg_probability,
    SUM(estimated_amount * probability / 100.0) as weighted_value
FROM opportunities
WHERE status = 'Open'
  AND is_deleted = FALSE
GROUP BY stage
ORDER BY 
    CASE stage
        WHEN 'Lead' THEN 1
        WHEN 'Proposal' THEN 2
        WHEN 'Quote' THEN 3
        WHEN 'Negotiation' THEN 4
    END;
```

### 7. Top Customers by Revenue

```sql
SELECT 
    c.code,
    c.name,
    c.customer_level,
    COUNT(DISTINCT o.id) as order_count,
    SUM(o.total_amount) as total_revenue,
    SUM(o.margin_amount) as total_profit
FROM customers c
JOIN orders o ON c.id = o.customer_id
WHERE o.status IN ('Delivered', 'Settled')
  AND o.created_at >= '2026-01-01'
GROUP BY c.id, c.code, c.name, c.customer_level
ORDER BY total_revenue DESC
LIMIT 20;
```

---

## Data Flow

### Order Lifecycle Flow

```
1. Opportunity Created
   └─> opportunities table

2. Opportunity Won
   └─> Create Order (Draft)
       └─> orders table

3. Add Order Items
   └─> Select SKUs
       └─> order_items table
       └─> Calculate totals (auto)

4. Order Approval
   └─> Update status to Approved
       └─> Lock exchange rate

5. Resource Provisioning
   └─> Create Resources
       └─> resources table
       └─> Add Tags
           └─> resource_tags table

6. Billing Cycle
   ├─> Import Vendor Bills
   │   └─> vendor_bills table
   │
   ├─> Generate Customer Bills
   │   └─> customer_bills table
   │
   └─> Create Reconciliation
       └─> reconciliations table
       └─> Check for mismatches

7. Payment Collection
   ├─> Create Invoice (optional)
   │   └─> invoices table
   │
   ├─> Create AR
   │   └─> account_receivables table
   │
   └─> Receive Payment
       └─> payments table
       └─> Update AR status
```

### Monthly Billing Flow

```
Day 1-3: Import Vendor Bills
├─> Fetch from vendor APIs
├─> Parse and normalize
└─> Insert to vendor_bills

Day 4-5: Generate Customer Bills
├─> Calculate usage from resources
├─> Apply pricing policies
├─> Create customer_bills (Draft)
└─> Review and confirm

Day 6-7: Cost Reconciliation
├─> Compare vendor bills vs. orders
├─> Calculate differences
├─> Flag mismatches (> 5%)
└─> Investigate discrepancies

Day 8-10: Send Bills & Create ARs
├─> Finalize customer_bills
├─> Generate invoices (if needed)
├─> Create account_receivables
└─> Send to customers

Day 11-30: Payment Collection
├─> Receive payments
├─> Record in payments table
├─> Allocate to ARs
└─> Update AR status
```

---

## Best Practices

### 1. Soft Delete Usage

Always check `is_deleted = FALSE` in queries:

```sql
-- Good
SELECT * FROM customers 
WHERE code = 'CUST001' 
  AND is_deleted = FALSE;

-- Bad (might return deleted records)
SELECT * FROM customers 
WHERE code = 'CUST001';
```

### 2. Audit Trail

All changes tracked via:
- `created_by` / `updated_by` (user ID)
- `created_at` / `updated_at` (timestamp)

### 3. Currency Handling

- Store amounts as `DECIMAL(15,2)`
- Always specify currency code
- Lock exchange rate at order approval

### 4. Date Ranges

- Use DATE type for dates (not TIMESTAMP)
- Index date columns for range queries
- Use inclusive ranges in queries

### 5. Performance

- Add indexes on frequently filtered columns
- Use composite indexes for multi-column filters
- Limit result sets with LIMIT
- Use connection pooling

---

## Migration Strategy

### Initial Setup

1. Create database
2. Run Alembic migrations
3. Verify schema
4. Create initial superuser
5. Seed reference data (vendors, SKUs)

### Future Changes

1. Never edit applied migrations
2. Create new migration for changes
3. Test upgrade/downgrade
4. Backup before production migration
5. Run during low-traffic window

---

## Conclusion

This schema provides a robust foundation for the OMP system with:

✅ Comprehensive business entity coverage  
✅ Proper referential integrity  
✅ Performance-optimized indexes  
✅ Audit trail on all tables  
✅ Soft delete capability  
✅ Scalable design for growth

For implementation details, see:
- `backend/MIGRATION_GUIDE.md` - Setup instructions
- `backend/app/models/` - SQLAlchemy models
- `backend/tests/fixtures.py` - Sample data
