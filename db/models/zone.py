import uuid
from decimal import Decimal

from sqlalchemy import (UUID, Boolean, Column, ForeignKey, Integer, Numeric,
                        String, Table, UniqueConstraint)
from sqlalchemy.orm import relationship

import db.models.plan

from . import Base, fever_models, metadata_obj

zones_table = Table(
    "zones",
    metadata_obj,
    *fever_models(),
    Column(
        "plan_id",
        UUID(as_uuid=True),
        ForeignKey("plans.id", ondelete="CASCADE"),
        nullable=False,
    ),
    Column("provider_zone_id", String(128), nullable=False),
    Column("name", String(256), nullable=False),
    Column("price", Numeric(12, 2), nullable=False),
    Column("capacity", Integer, nullable=False),
    Column("numbered", Boolean, nullable=False),
    UniqueConstraint(
        "provider_zone_id", "plan_id", "numbered", name="uq_zone_per_plan"
    ),
)


class Zone(Base):
    __table__ = zones_table

    plan_id: uuid.UUID

    provider_zone_id: str
    name: str
    price: Decimal
    capacity: int
    numbered: bool

    plan: "db.models.plan.Plan" = relationship("Plan", back_populates="zones")

    __mapper_args__ = {
        "properties": {
            "plan": relationship("Plan", back_populates="zones"),
        }
    }
