from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, JSON, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from ..database import Base


class Customer(Base):
    __tablename__ = "customers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String, unique=True, index=True)
    phone = Column(String, unique=True, index=True)
    name = Column(String)

    # Persona and Journey
    persona = Column(String, index=True)  # P1, P2, P3, P4, P5
    journey_stage = Column(String, index=True)  # Awareness, Consideration, Purchase, Experience, Loyalty

    # Purchase metrics
    first_purchase_date = Column(DateTime, nullable=True)
    last_purchase_date = Column(DateTime, nullable=True)
    total_orders = Column(Integer, default=0)
    total_revenue = Column(Float, default=0.0)
    avg_order_value = Column(Float, default=0.0)

    # Demographics
    location = Column(String, nullable=True)

    # Metadata
    metadata = Column(JSON, nullable=True)  # Additional customer attributes

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    orders = relationship("Order", back_populates="customer", cascade="all, delete-orphan")
    events = relationship("Event", back_populates="customer", cascade="all, delete-orphan")
    messages = relationship("Message", back_populates="customer", cascade="all, delete-orphan")


class Order(Base):
    __tablename__ = "orders"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.id"), index=True)

    order_date = Column(DateTime, index=True)
    total_amount = Column(Float)
    products = Column(JSON)  # Array of product IDs and quantities
    status = Column(String)  # completed, pending, cancelled

    # Additional order data
    metadata = Column(JSON, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    customer = relationship("Customer", back_populates="orders")


class Event(Base):
    __tablename__ = "events"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.id"), nullable=True, index=True)

    event_type = Column(String, index=True)  # page_view, add_to_cart, social_engagement, etc.
    event_data = Column(JSON)  # Event-specific data
    timestamp = Column(DateTime, index=True)

    # Source tracking
    source = Column(String)  # appsflyer, web, social, etc.

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    customer = relationship("Customer", back_populates="events")
