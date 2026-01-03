from sqlalchemy import Column, String, DateTime, JSON, Integer, Float, ForeignKey, ARRAY
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from ..database import Base


class Campaign(Base):
    __tablename__ = "campaigns"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    name = Column(String, nullable=False)
    campaign_type = Column(String, index=True)  # promotional, transactional, re-engagement, etc.

    # Targeting
    target_personas = Column(ARRAY(String), nullable=True)  # [P1, P2]
    target_journey_stages = Column(ARRAY(String), nullable=True)  # [Purchase, Loyalty]

    # Scheduling
    schedule = Column(JSON, nullable=True)  # Send time rules, frequency
    is_automated = Column(String, default=False)  # Auto-trigger vs manual

    # Status
    status = Column(String, default="draft", index=True)  # draft, active, paused, completed

    # Metadata
    metadata = Column(JSON, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    messages = relationship("Message", back_populates="campaign", cascade="all, delete-orphan")
    ab_results = relationship("ABTestResult", back_populates="campaign", cascade="all, delete-orphan")


class ABTestResult(Base):
    """Stores A/B test performance metrics"""
    __tablename__ = "ab_test_results"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    campaign_id = Column(UUID(as_uuid=True), ForeignKey("campaigns.id"), index=True)

    variant_id = Column(String, index=True)  # A, B, C

    # Performance metrics
    sends = Column(Integer, default=0)
    opens = Column(Integer, default=0)
    clicks = Column(Integer, default=0)
    conversions = Column(Integer, default=0)
    revenue = Column(Float, default=0.0)

    # Calculated rates
    open_rate = Column(Float, default=0.0)
    click_rate = Column(Float, default=0.0)
    conversion_rate = Column(Float, default=0.0)

    # Statistical significance
    is_significant = Column(String, default=False)
    confidence_level = Column(Float, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    campaign = relationship("Campaign", back_populates="ab_results")
