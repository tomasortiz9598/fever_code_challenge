from datetime import datetime
from typing import Sequence
from fastapi import Depends
from sqlalchemy.orm.session import Session
from sqlalchemy import Row, func, select
from db.models.plan import Plan
from db.models.base_plan import BasePlan
from db.models.zone import Zone
from api.dependencies.db import get_db


class PlansRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_plans(self):
        return self.db.query(Plan).all()

    def filter_plans_by_date_range(self, starts_at: datetime | None = None, ends_at: datetime | None = None) -> Sequence[Row]:
        base_query = (
            select(
                Plan.id,
                BasePlan.title,
                Plan.starts_at,
                Plan.ends_at,
                func.min(Zone.price).label("min_price"),
                func.max(Zone.price).label("max_price"),
            )
            .join(BasePlan, BasePlan.id == Plan.base_plan_id)
            .join(Zone, Zone.plan_id == Plan.id, isouter=True)
            .where(Plan.ever_online.is_(False), BasePlan.sell_mode_online.is_(True)) # type: ignore
        )
        if ends_at:
            base_query = base_query.where(Plan.ends_at <= ends_at)
        if starts_at:
            base_query = base_query.where(Plan.starts_at >= starts_at)

        return self.db.execute(
            base_query.group_by(
                Plan.id, BasePlan.title, Plan.starts_at, Plan.ends_at
            ).order_by(Plan.starts_at)
        ).all()

def get_plans_repository(db: Session = Depends(get_db)) -> PlansRepository:
    return PlansRepository(db)