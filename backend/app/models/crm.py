from __future__ import annotations

from datetime import date, datetime, time

from sqlalchemy import JSON, Column, Date, DateTime, ForeignKey, Integer, String, Time, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship

from app.database import Base

JSON_LIST = JSON().with_variant(JSONB, "postgresql")


class HCP(Base):
    __tablename__ = "hcps"

    id = Column(Integer, primary_key=True)
    name = Column(String(255), unique=True, index=True, nullable=False)
    specialty = Column(String(120), index=True)
    city = Column(String(120), index=True)
    organization = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    interactions = relationship("Interaction", back_populates="hcp")


class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True)
    hcp_id = Column(ForeignKey("hcps.id"), nullable=True)
    interaction_type = Column(String(80))
    interaction_date = Column(Date)
    interaction_time = Column(Time)
    attendees = Column(JSON_LIST, default=list)
    topics_discussed = Column(JSON_LIST, default=list)
    sentiment = Column(String(80))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    hcp = relationship("HCP", back_populates="interactions")
    materials = relationship("InteractionMaterial", back_populates="interaction", cascade="all, delete-orphan")
    samples = relationship("InteractionSample", back_populates="interaction", cascade="all, delete-orphan")
    follow_ups = relationship("FollowUp", back_populates="interaction", cascade="all, delete-orphan")


class Material(Base):
    __tablename__ = "materials"

    id = Column(Integer, primary_key=True)
    name = Column(String(255), unique=True, index=True, nullable=False)
    product_name = Column(String(120))


class InteractionMaterial(Base):
    __tablename__ = "interaction_materials"
    __table_args__ = (UniqueConstraint("interaction_id", "material_id", name="uq_interaction_material"),)

    id = Column(Integer, primary_key=True)
    interaction_id = Column(ForeignKey("interactions.id"), nullable=False)
    material_id = Column(ForeignKey("materials.id"), nullable=False)

    interaction = relationship("Interaction", back_populates="materials")
    material = relationship("Material")


class InteractionSample(Base):
    __tablename__ = "interaction_samples"

    id = Column(Integer, primary_key=True)
    interaction_id = Column(ForeignKey("interactions.id"), nullable=False)
    product_name = Column(String(255), nullable=False)
    quantity = Column(Integer, nullable=False)

    interaction = relationship("Interaction", back_populates="samples")


class FollowUp(Base):
    __tablename__ = "follow_ups"

    id = Column(Integer, primary_key=True)
    interaction_id = Column(ForeignKey("interactions.id"), nullable=False)
    hcp_id = Column(ForeignKey("hcps.id"), nullable=True)
    due_date = Column(Date, nullable=False)
    purpose = Column(String(500), nullable=False)
    status = Column(String(50), default="Open")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    interaction = relationship("Interaction", back_populates="follow_ups")
    hcp = relationship("HCP")
