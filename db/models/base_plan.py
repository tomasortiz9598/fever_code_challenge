from dataclasses import field
from typing import List

from sqlalchemy import Boolean, Column, String, Table
from sqlalchemy.orm import relationship

import db.models.plan

from . import Base, fever_models, metadata_obj

base_plan_table = Table(
    "base_plans",
    metadata_obj,
    *fever_models(),
    Column("provider_base_plan_id", String(128), unique=True, nullable=False),
    Column("title", String(512), nullable=False),
    Column("sell_mode_online", Boolean, default=False, nullable=False, index=True),
    Column("organizer_company_id", String(512), nullable=True)
)


class BasePlan(Base):
    __table__ = base_plan_table

    provider_base_plan_id: str
    title: str
    sell_mode_online: bool
    organizer_company_id: str

    plans: List["db.models.plan.Plan"] = field(init=False)

    __mapper_args__ = {
        "properties": {
            "plans": relationship(
                "Plan", back_populates="base_plan", cascade="all, delete-orphan"
            ),
        }
    }

