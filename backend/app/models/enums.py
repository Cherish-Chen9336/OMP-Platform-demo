"""
Business Enums Module

This module contains all enumeration types used across the OMP system.
Using enums ensures:
1. Data consistency: Only valid values can be stored
2. Type safety: IDE autocomplete and type checking
3. Database constraints: Enforced at the DB level
4. Self-documenting: Clear set of valid values

All enums inherit from str to work seamlessly with JSON serialization.
"""

from enum import Enum


# ============================================================================
# VENDOR RELATED ENUMS
# ============================================================================

class VendorType(str, Enum):
    """
    Type of cloud service vendor.
    
    - IaaS: Infrastructure as a Service (AWS EC2, GCP Compute)
    - PaaS: Platform as a Service (Heroku, App Engine)
    - SaaS: Software as a Service (Salesforce, Office 365)
    """
    IAAS = "IaaS"
    PAAS = "PaaS"
    SAAS = "SaaS"


class CooperationLevel(str, Enum):
    """
    Partnership tier with the vendor.
    
    Higher levels typically get:
    - Better pricing/discounts
    - Priority support
    - Dedicated account managers
    - Co-marketing opportunities
    """
    SILVER = "Silver"
    GOLD = "Gold"
    PLATINUM = "Platinum"


# ============================================================================
# CUSTOMER RELATED ENUMS
# ============================================================================

class CustomerType(str, Enum):
    """
    Customer organization type.
    
    Used for:
    - Tailored pricing strategies
    - Different service levels
    - Credit limit policies
    """
    ENTERPRISE = "Enterprise"  # Large corporations (500+ employees)
    SMB = "SMB"                # Small/Medium Business (10-499 employees)
    INDIVIDUAL = "Individual"  # Sole proprietors, freelancers


class CustomerLevel(str, Enum):
    """
    Customer tier based on revenue, strategic importance.
    
    Affects:
    - Pricing policies
    - Payment terms
    - Support SLA
    - Account management resources
    """
    STANDARD = "Standard"
    VIP = "VIP"
    STRATEGIC = "Strategic"  # Top-tier accounts


class RiskLevel(str, Enum):
    """
    Credit/payment risk assessment.
    
    Determined by:
    - Payment history
    - Outstanding balance
    - Credit score
    - Industry stability
    
    Actions:
    - HIGH: Require prepayment, reduce credit limit
    - MEDIUM: Standard monitoring
    - LOW: Extended credit terms available
    """
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


# ============================================================================
# SALES & OPPORTUNITY ENUMS
# ============================================================================

class OpportunityStage(str, Enum):
    """
    Sales pipeline stage.
    
    Typical flow:
    Lead → Proposal → Quote → Negotiation → Won/Lost
    """
    LEAD = "Lead"                # Initial contact, qualification
    PROPOSAL = "Proposal"        # Technical solution proposed
    QUOTE = "Quote"              # Pricing provided
    NEGOTIATION = "Negotiation"  # Terms being discussed
    WON = "Won"                  # Deal closed successfully
    LOST = "Lost"                # Deal lost to competitor or abandoned


# ============================================================================
# ORDER RELATED ENUMS
# ============================================================================

class OrderType(str, Enum):
    """
    Type of order transaction.
    
    Affects:
    - Pricing calculation (renewals may get discounts)
    - Resource provisioning workflow
    - Commission calculation
    - Approval requirements
    """
    NEW_PURCHASE = "NewPurchase"  # First-time purchase
    RENEWAL = "Renewal"           # Existing service renewal
    UPGRADE = "Upgrade"           # Increase capacity/features
    DOWNGRADE = "Downgrade"       # Decrease capacity
    MIGRATION = "Migration"       # Move between regions/vendors


class OrderStatus(str, Enum):
    """
    Order lifecycle status.
    
    Workflow:
    Draft → PendingApproval → Approved → InDelivery → Delivered → Settled
    
    Can be Cancelled at any stage before Delivered.
    """
    DRAFT = "Draft"                      # Being created
    PENDING_APPROVAL = "PendingApproval" # Awaiting manager approval
    APPROVED = "Approved"                # Ready for delivery
    IN_DELIVERY = "InDelivery"          # Resources being provisioned
    DELIVERED = "Delivered"              # Resources active
    SETTLED = "Settled"                  # Fully billed and paid
    CANCELLED = "Cancelled"              # Order cancelled


# ============================================================================
# BILLING & FINANCE ENUMS
# ============================================================================

class BillStatus(str, Enum):
    """
    Customer bill status.
    
    Workflow:
    Draft → Confirmed → Sent → Paid
    """
    DRAFT = "Draft"          # Being prepared
    CONFIRMED = "Confirmed"  # Verified and finalized
    SENT = "Sent"           # Sent to customer
    PAID = "Paid"           # Payment received


class PaymentStatus(str, Enum):
    """
    Payment collection status for AR.
    
    - PENDING: Invoice issued, payment expected
    - PARTIAL_PAID: Some payment received
    - PAID: Fully paid
    - OVERDUE: Past due date
    - WRITTEN_OFF: Uncollectable debt
    """
    PENDING = "Pending"
    PARTIAL_PAID = "PartialPaid"
    PAID = "Paid"
    OVERDUE = "Overdue"
    WRITTEN_OFF = "WrittenOff"


class ReconciliationStatus(str, Enum):
    """
    Cost reconciliation status.
    
    Process:
    1. Import vendor bills
    2. Compare with expected costs (from orders)
    3. Investigate differences
    4. Resolve and adjust
    """
    PENDING = "Pending"      # Not yet reviewed
    MATCHED = "Matched"      # Vendor bill matches expected cost
    MISMATCH = "Mismatch"    # Discrepancy found
    RESOLVED = "Resolved"    # Discrepancy explained and handled


# ============================================================================
# RESOURCE ENUMS
# ============================================================================

class ResourceStatus(str, Enum):
    """
    Cloud resource operational status.
    
    Used for:
    - Billing control (stopped resources may have reduced cost)
    - Capacity planning
    - Cost allocation
    """
    RUNNING = "Running"
    STOPPED = "Stopped"
    TERMINATED = "Terminated"  # Permanently deleted


# ============================================================================
# PRODUCT ENUMS
# ============================================================================

class ProductCategory(str, Enum):
    """
    Cloud product category.
    
    Used for:
    - Product catalog organization
    - Reporting by category
    - Specialized pricing rules
    """
    COMPUTE = "Compute"      # VMs, containers, serverless
    STORAGE = "Storage"      # Object storage, block storage
    NETWORK = "Network"      # VPC, Load Balancers, CDN
    DATABASE = "Database"    # RDS, NoSQL, Data warehouses
    SECURITY = "Security"    # Firewalls, encryption, identity
    AI_ML = "AI_ML"         # Machine learning services
    OTHER = "Other"          # Miscellaneous services


class BillingUnit(str, Enum):
    """
    Unit of measurement for billing.
    
    Examples:
    - HOUR: VM instances ($0.10/hour)
    - MONTH: SaaS subscriptions ($50/month)
    - GB: Storage ($0.023/GB/month)
    - REQUEST: API calls ($0.20/1M requests)
    """
    HOUR = "Hour"
    DAY = "Day"
    MONTH = "Month"
    YEAR = "Year"
    GB = "GB"
    TB = "TB"
    REQUEST = "Request"


# ============================================================================
# POLICY ENUMS
# ============================================================================

class PolicyType(str, Enum):
    """
    Pricing policy type.
    
    - DISCOUNT: Direct price reduction (e.g., 10% off)
    - REBATE: Cash back after billing (e.g., 5% rebate quarterly)
    - SPECIAL_PRICE: Fixed price override for specific customers
    """
    DISCOUNT = "Discount"
    REBATE = "Rebate"
    SPECIAL_PRICE = "SpecialPrice"


class ApprovalStatus(str, Enum):
    """
    Generic approval workflow status.
    
    Used for:
    - Pricing policies
    - Special discounts
    - Large orders
    """
    DRAFT = "Draft"
    PENDING = "Pending"
    APPROVED = "Approved"
    REJECTED = "Rejected"
    EXPIRED = "Expired"  # Time-limited approval expired


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_enum_values(enum_class: type[Enum]) -> list[str]:
    """
    Get all values from an enum class.
    
    Useful for:
    - API documentation
    - Form dropdowns
    - Validation messages
    
    Args:
        enum_class: The enum class to extract values from
        
    Returns:
        List of enum values
        
    Example:
        >>> get_enum_values(OrderStatus)
        ['Draft', 'PendingApproval', 'Approved', ...]
    """
    return [item.value for item in enum_class]


def get_enum_choices(enum_class: type[Enum]) -> list[tuple[str, str]]:
    """
    Get enum choices as (value, label) tuples.
    
    Useful for:
    - Form field choices
    - Admin interfaces
    
    Args:
        enum_class: The enum class
        
    Returns:
        List of (value, label) tuples
        
    Example:
        >>> get_enum_choices(CustomerType)
        [('Enterprise', 'Enterprise'), ('SMB', 'SMB'), ...]
    """
    return [(item.value, item.name) for item in enum_class]
