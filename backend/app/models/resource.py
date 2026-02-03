"""
Resource Management Models

This module contains models for managing cloud resources (台账).

Entities:
- Resource: Cloud resources provisioned for customers (VMs, storage, databases, etc.)
- ResourceTag: Key-value tags for resource categorization and cost allocation
"""

from datetime import datetime
from typing import Optional, Dict
from sqlalchemy import (
    Column, String, Integer, DateTime, ForeignKey,
    Enum as SQLEnum, Index, UniqueConstraint
)
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.models.base import BaseModel
from app.models.enums import ResourceStatus


class Resource(Base, BaseModel):
    """
    Cloud resource instance.
    
    Represents an actual cloud resource (VM, storage bucket, database, etc.)
    provisioned for a customer. Essential for:
    - Resource inventory tracking
    - Cost allocation and billing
    - Usage monitoring
    - Resource lifecycle management
    
    Business Rules:
    - Each resource belongs to a vendor (where it's hosted)
    - Each resource is allocated to a customer
    - Resources may be linked to an order (if purchased through our system)
    - Resource ID should match vendor's identifier for reconciliation
    - Resources can be tagged for flexible categorization
    - Project code enables cost center allocation
    
    Resource Lifecycle:
    1. Running: Resource is active and generating costs
    2. Stopped: Resource is paused (may have reduced costs)
    3. Terminated: Resource is permanently deleted
    
    Example:
    - Resource Type: "Instance"
    - Vendor: AWS
    - Vendor Resource ID: "i-0abc123def456789"
    - Customer: CUST001
    - Status: Running
    - Tags: {"Environment": "Production", "Department": "Engineering"}
    """
    
    __tablename__ = "resources"
    
    # ========================================================================
    # VENDOR RELATIONSHIPS
    # ========================================================================
    
    vendor_id = Column(
        Integer,
        ForeignKey("vendors.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
        comment="Vendor hosting this resource (AWS, GCP, etc.)"
    )
    
    vendor_account_id = Column(
        String(100),
        nullable=False,
        index=True,
        comment="Vendor's account identifier where resource is hosted"
    )
    
    # ========================================================================
    # RESOURCE IDENTIFICATION
    # ========================================================================
    
    resource_id = Column(
        String(255),
        nullable=False,
        index=True,
        comment="Vendor's resource identifier (e.g., 'i-0abc123', 'bucket-name')"
    )
    
    resource_type = Column(
        String(100),
        nullable=False,
        index=True,
        comment="Type of resource (Instance, Storage, Database, LoadBalancer, etc.)"
    )
    
    resource_name = Column(
        String(255),
        nullable=True,
        comment="Human-readable name or description"
    )
    
    # ========================================================================
    # LOCATION
    # ========================================================================
    
    region = Column(
        String(100),
        nullable=False,
        index=True,
        comment="Geographic region (e.g., 'us-east-1', 'asia-southeast1')"
    )
    
    # ========================================================================
    # CUSTOMER & ORDER RELATIONSHIPS
    # ========================================================================
    
    customer_id = Column(
        Integer,
        ForeignKey("customers.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
        comment="Customer who owns this resource"
    )
    
    order_id = Column(
        Integer,
        ForeignKey("orders.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="Order that provisioned this resource (if applicable)"
    )
    
    # ========================================================================
    # COST ALLOCATION
    # ========================================================================
    
    project_code = Column(
        String(100),
        nullable=True,
        index=True,
        comment="Project or cost center code for allocation"
    )
    
    # ========================================================================
    # STATUS & LIFECYCLE
    # ========================================================================
    
    status = Column(
        SQLEnum(ResourceStatus),
        default=ResourceStatus.RUNNING,
        nullable=False,
        index=True,
        comment="Current resource status (Running/Stopped/Terminated)"
    )
    
    provisioned_at = Column(
        DateTime,
        nullable=True,
        comment="When resource was provisioned"
    )
    
    terminated_at = Column(
        DateTime,
        nullable=True,
        comment="When resource was terminated"
    )
    
    # ========================================================================
    # RELATIONSHIPS
    # ========================================================================
    
    vendor = relationship(
        "Vendor",
        back_populates="resources",
        lazy="select"
    )
    
    customer = relationship(
        "Customer",
        back_populates="resources",
        lazy="select"
    )
    
    order = relationship(
        "Order",
        back_populates="resources",
        lazy="select"
    )
    
    resource_tags = relationship(
        "ResourceTag",
        back_populates="resource",
        lazy="select",
        cascade="all, delete-orphan"
    )
    
    vendor_bills = relationship(
        "VendorBill",
        back_populates="resource",
        lazy="select"
    )
    
    # ========================================================================
    # CONSTRAINTS & INDEXES
    # ========================================================================
    
    __table_args__ = (
        Index("ix_resources_vendor_account", "vendor_id", "vendor_account_id"),
        Index("ix_resources_customer_status", "customer_id", "status"),
        Index("ix_resources_type_status", "resource_type", "status"),
        Index("ix_resources_region_status", "region", "status"),
        Index("ix_resources_project", "project_code"),
        # Unique constraint: vendor + account + resource_id should be unique
        UniqueConstraint("vendor_id", "vendor_account_id", "resource_id", 
                        name="uq_vendor_resource"),
        {"comment": "Cloud resources provisioned for customers (inventory)"}
    )
    
    def __repr__(self) -> str:
        return f"<Resource(id={self.id}, type={self.resource_type}, resource_id={self.resource_id}, status={self.status})>"
    
    def is_active(self) -> bool:
        """Check if resource is currently active (running or stopped)."""
        return self.status in [ResourceStatus.RUNNING, ResourceStatus.STOPPED] and not self.is_deleted
    
    def is_generating_costs(self) -> bool:
        """Check if resource is likely generating costs."""
        # Running resources always generate costs
        # Stopped resources may generate reduced costs (e.g., storage fees)
        # Terminated resources don't generate costs
        return self.status in [ResourceStatus.RUNNING, ResourceStatus.STOPPED]
    
    def terminate(self, terminated_by: Optional[int] = None) -> None:
        """
        Mark resource as terminated.
        
        Args:
            terminated_by: User ID who terminated the resource
        """
        self.status = ResourceStatus.TERMINATED
        self.terminated_at = datetime.utcnow()
        if terminated_by:
            self.updated_by = terminated_by
    
    def get_tags_dict(self) -> Dict[str, str]:
        """
        Get resource tags as a dictionary.
        
        Returns:
            Dictionary of tag key-value pairs
            
        Example:
            {"Environment": "Production", "Department": "Engineering"}
        """
        return {tag.tag_key: tag.tag_value for tag in self.resource_tags}
    
    def get_tag_value(self, key: str) -> Optional[str]:
        """
        Get value for a specific tag key.
        
        Args:
            key: Tag key to look up
            
        Returns:
            Tag value if found, None otherwise
        """
        for tag in self.resource_tags:
            if tag.tag_key == key:
                return tag.tag_value
        return None


class ResourceTag(Base, BaseModel):
    """
    Key-value tag for resource categorization.
    
    Tags enable flexible resource organization and cost allocation.
    Common use cases:
    - Environment tagging: "Environment" = "Production" / "Staging" / "Dev"
    - Department tagging: "Department" = "Engineering" / "Marketing" / "Sales"
    - Cost center tagging: "CostCenter" = "CC1001"
    - Application tagging: "Application" = "WebApp" / "API" / "Database"
    - Owner tagging: "Owner" = "team-a@company.com"
    
    Business Rules:
    - Each resource can have multiple tags
    - Tag keys should be unique per resource (no duplicate keys)
    - Tags are used for:
      * Cost allocation reports
      * Resource filtering and search
      * Automated policy enforcement
      * Billing breakdowns
    
    Example:
        Resource: EC2 instance i-0abc123
        Tags:
          - {"tag_key": "Environment", "tag_value": "Production"}
          - {"tag_key": "Department", "tag_value": "Engineering"}
          - {"tag_key": "Owner", "tag_value": "john@company.com"}
    """
    
    __tablename__ = "resource_tags"
    
    # ========================================================================
    # RELATIONSHIPS
    # ========================================================================
    
    resource_id = Column(
        Integer,
        ForeignKey("resources.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Resource this tag belongs to"
    )
    
    # ========================================================================
    # TAG KEY-VALUE
    # ========================================================================
    
    tag_key = Column(
        String(128),
        nullable=False,
        index=True,
        comment="Tag key (e.g., 'Environment', 'Department')"
    )
    
    tag_value = Column(
        String(256),
        nullable=False,
        comment="Tag value (e.g., 'Production', 'Engineering')"
    )
    
    # ========================================================================
    # RELATIONSHIPS
    # ========================================================================
    
    resource = relationship(
        "Resource",
        back_populates="resource_tags",
        lazy="select"
    )
    
    # ========================================================================
    # CONSTRAINTS & INDEXES
    # ========================================================================
    
    __table_args__ = (
        # Unique constraint: Each resource can have a tag key only once
        UniqueConstraint("resource_id", "tag_key", name="uq_resource_tag_key"),
        Index("ix_resource_tags_key_value", "tag_key", "tag_value"),
        {"comment": "Key-value tags for resource categorization and cost allocation"}
    )
    
    def __repr__(self) -> str:
        return f"<ResourceTag(resource_id={self.resource_id}, key={self.tag_key}, value={self.tag_value})>"
