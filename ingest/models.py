from datetime import datetime
from decimal import Decimal
from typing import List

from pydantic import BaseModel


class ZoneIn(BaseModel):
    provider_zone_id: str
    name: str
    price: Decimal
    capacity: int | None = None
    numbered: bool | None = None


class PlanIn(BaseModel):
    provider_plan_id: str
    starts_at: datetime
    ends_at: datetime
    sell_from: datetime
    sell_to: datetime
    ever_online: bool
    zones: List[ZoneIn] = []


class BasePlanIn(BaseModel):
    provider_base_plan_id: str
    title: str
    sell_mode_online: bool
    organizer_company_id: str
    plans: List[PlanIn] = []
