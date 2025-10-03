import uuid
from datetime import datetime
from typing import List

from sqlalchemy import (UUID, Boolean, Column, DateTime, ForeignKey, String,
                        Table, UniqueConstraint)
from sqlalchemy.orm import relationship

import db.models.base_plan
import db.models.zone

from . import Base, fever_models, metadata_obj

plan_table = Table(
    "plans",
    metadata_obj,
    *fever_models(),
    Column(
        "base_plan_id",
        UUID(as_uuid=True),
        ForeignKey("base_plans.id", ondelete="CASCADE"),
        nullable=False,
    ),
    Column("provider_plan_id", String(128), nullable=False),
    Column("starts_at", DateTime(timezone=True), nullable=False, index=True),
    Column("ends_at", DateTime(timezone=True), nullable=False, index=True),
    Column("sell_from", DateTime(timezone=True), nullable=False),
    Column("sell_to", DateTime(timezone=True), nullable=False),
    Column("ever_online", Boolean, default=False, nullable=False, index=True),
    UniqueConstraint("base_plan_id", "provider_plan_id", name="uq_plan_per_base"),
)


class Plan(Base):
    __table__ = plan_table

    base_plan_id: uuid.UUID
    provider_plan_id: str

    starts_at: datetime
    ends_at: datetime

    sell_from: datetime
    sell_to: datetime

    ever_online: bool

    base_plan: "db.models.base_plan.BasePlan" = relationship(
        "BasePlan", back_populates="plans"
    )
    zones: List["db.models.zone.Zone"] = relationship(
        "Zone", back_populates="plan", cascade="all, delete-orphan"
    )

    __mapper_args__ = {
        "properties": {
            "base_plan": relationship("BasePlan", back_populates="plans"),
            "zones": relationship(
                "Zone", back_populates="plan", cascade="all, delete-orphan"
            ),
        }
    }
