from sqlalchemy import Column, String, Float, DateTime, JSON, Text
from sqlalchemy.dialects.postgresql import UUID
from pgvector.sqlalchemy import Vector
from datetime import datetime
import uuid
from ..database import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Basic info
    name = Column(String, nullable=False)
    category = Column(String, index=True)
    sku = Column(String, unique=True, index=True)
    price = Column(Float)

    # Rich metadata
    description = Column(Text, nullable=True)
    health_benefits = Column(JSON, nullable=True)  # Array of benefits
    processing_method = Column(String, nullable=True)
    persona_fit = Column(JSON, nullable=True)  # {P1: 0.9, P2: 0.3, ...}

    # Additional metadata
    metadata = Column(JSON, nullable=True)

    # Vector embedding for semantic search (1536 dimensions for Claude embeddings)
    embedding = Column(Vector(1536), nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
