from datetime import datetime

from fastapi import APIRouter, Depends

from api. dependencies.plans_repository import PlansRepository, get_plans_repository


from api.types import EventList, EventSummary, Response
from api.exceptions import InvalidRequest

router = APIRouter()


@router.get("/", response_model=Response)
def search_events(
    starts_at: datetime | None = None,
    ends_at: datetime | None = None,
    plans_repository: PlansRepository = Depends(get_plans_repository),
) -> Response:
    if ends_at and starts_at:
        if ends_at <= starts_at:
            raise InvalidRequest("ends_at must be greater than starts_at")

    rows = plans_repository.filter_plans_by_date_range(starts_at, ends_at)

    return Response(
        data=EventList(
            events=[
                EventSummary(
                    id=r.id,
                    title=r.title,
                    start_date=r.starts_at.date(),
                    start_time=r.starts_at.time(),
                    end_date=r.ends_at.date(),
                    end_time=r.ends_at.time(),
                    min_price=r.min_price,
                    max_price=r.max_price,
                )
                for r in rows
            ]
        )
    )
