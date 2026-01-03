from sqlalchemy import Column, String, DateTime, ForeignKey, JSON, Text, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from ..database import Base


class Message(Base):
    __tablename__ = "messages"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.id"), index=True)
    campaign_id = Column(UUID(as_uuid=True), ForeignKey("campaigns.id"), nullable=True, index=True)

    message_text = Column(Text, nullable=False)
    variant_id = Column(String, index=True)  # A, B, C for A/B testing
    channel = Column(String, index=True)  # whatsapp, email, sms, rcs, push

    # Scheduling
    send_time = Column(DateTime, nullable=True)
    sent_at = Column(DateTime, nullable=True)

    # Status
    status = Column(String, default="draft", index=True)  # draft, approved, sent, failed

    # Recommendations and context
    recommended_products = Column(JSON, nullable=True)  # Array of product IDs
    metadata = Column(JSON, nullable=True)  # Persona, journey stage, generation context

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    customer = relationship("Customer", back_populates="messages")
    campaign = relationship("Campaign", back_populates="messages")
    variants = relationship("MessageVariant", back_populates="message", cascade="all, delete-orphan")


class MessageVariant(Base):
    """Stores A/B test variants for messages"""
    __tablename__ = "message_variants"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    message_id = Column(UUID(as_uuid=True), ForeignKey("messages.id"), index=True)

    variant_label = Column(String)  # A, B, C
    message_text = Column(Text, nullable=False)
    is_selected = Column(Boolean, default=False)  # Which variant was chosen

    # Variant-specific metadata
    metadata = Column(JSON, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    message = relationship("Message", back_populates="variants")
