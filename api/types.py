import uuid
from datetime import date, time
from decimal import Decimal

from pydantic import BaseModel


class EventSummary(BaseModel):
    id: uuid.UUID
    title: str
    start_date: date
    start_time: time | None = None
    end_date: date | None = None
    end_time: time | None = None
    min_price: Decimal | None = None
    max_price: Decimal | None = None


class EventList(BaseModel):
    events: list[EventSummary]


class ErrorBody(BaseModel):
    code: str
    message: str


class Response(BaseModel):
    error: ErrorBody | None = None
    data: EventList | None = None
