from datetime import datetime, timezone
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from api.dependencies.db import get_db
from api.handler import app
from db.models.base_plan import BasePlan
from db.models.plan import Plan
from db.models.zone import Zone


@pytest.fixture
def db_base_plan(session: Session) -> BasePlan:
    base_plan = BasePlan(
        provider_base_plan_id="db_test_plan",
        title="Test Base Plan",
        sell_mode_online=True,
        organizer_company_id="test_company",
    )
    session.add(base_plan)
    session.flush()
    return base_plan


@pytest.fixture
def db_plan_sold_out(session: Session, db_base_plan: BasePlan) -> Plan:
    plan = Plan(
        base_plan_id=db_base_plan.id,
        provider_plan_id="db_test_plan_1",
        starts_at=datetime(2021, 6, 1, 20, 0, 0, tzinfo=timezone.utc),
        ends_at=datetime(2021, 6, 1, 22, 0, 0, tzinfo=timezone.utc),
        sell_from=datetime(2021, 1, 1, 0, 0, 0, tzinfo=timezone.utc),
        sell_to=datetime(2021, 5, 31, 20, 0, 0, tzinfo=timezone.utc),
        ever_online=True,
    )
    session.add(plan)
    session.flush()
    return plan


@pytest.fixture
def populated_db(session: Session) -> Session:
    base_plan_1 = BasePlan(
        provider_base_plan_id="291",
        title="Camela en concierto",
        sell_mode_online=True,
        organizer_company_id="company_1",
    )

    base_plan_2 = BasePlan(
        provider_base_plan_id="1591",
        title="Los Morancos",
        sell_mode_online=True,
        organizer_company_id="company_2",
    )

    base_plan_3 = BasePlan(
        provider_base_plan_id="322",
        title="Pantomima Full",
        sell_mode_online=False,
        organizer_company_id="company_3",
    )

    session.add_all([base_plan_1, base_plan_2, base_plan_3])
    session.flush()

    plan_1 = Plan(
        base_plan_id=base_plan_1.id,
        provider_plan_id="291",
        starts_at=datetime(2021, 6, 30, 21, 0, 0, tzinfo=timezone.utc),
        ends_at=datetime(2021, 6, 30, 22, 0, 0, tzinfo=timezone.utc),
        sell_from=datetime(2020, 7, 1, 0, 0, 0, tzinfo=timezone.utc),
        sell_to=datetime(2021, 6, 30, 20, 0, 0, tzinfo=timezone.utc),
        ever_online=False,
    )

    plan_2 = Plan(
        base_plan_id=base_plan_2.id,
        provider_plan_id="1642",
        starts_at=datetime(2021, 7, 31, 20, 0, 0, tzinfo=timezone.utc),
        ends_at=datetime(2021, 7, 31, 21, 0, 0, tzinfo=timezone.utc),
        sell_from=datetime(2021, 1, 1, 0, 0, 0, tzinfo=timezone.utc),
        sell_to=datetime(2021, 7, 30, 19, 0, 0, tzinfo=timezone.utc),
        ever_online=False,
    )

    plan_3 = Plan(
        base_plan_id=base_plan_3.id,
        provider_plan_id="1642",
        starts_at=datetime(2021, 2, 10, 20, 0, 0, tzinfo=timezone.utc),
        ends_at=datetime(2021, 2, 10, 21, 30, 0, tzinfo=timezone.utc),
        sell_from=datetime(2021, 1, 1, 0, 0, 0, tzinfo=timezone.utc),
        sell_to=datetime(2021, 2, 9, 19, 50, 0, tzinfo=timezone.utc),
        ever_online=False,
    )

    session.add_all([plan_1, plan_2, plan_3])
    session.flush()

    zone_1_1 = Zone(
        plan_id=plan_1.id,
        provider_zone_id="40",
        name="Platea",
        price=Decimal("20.00"),
        capacity=243,
        numbered=True,
    )

    zone_1_2 = Zone(
        plan_id=plan_1.id,
        provider_zone_id="38",
        name="Grada 2",
        price=Decimal("15.00"),
        capacity=100,
        numbered=False,
    )

    zone_1_3 = Zone(
        plan_id=plan_1.id,
        provider_zone_id="30",
        name="A28",
        price=Decimal("30.00"),
        capacity=90,
        numbered=True,
    )

    zone_2_1 = Zone(
        plan_id=plan_2.id,
        provider_zone_id="186",
        name="Amfiteatre",
        price=Decimal("75.00"),
        capacity=50,
        numbered=True,
    )

    zone_2_2 = Zone(
        plan_id=plan_2.id,
        provider_zone_id="187",
        name="Amfiteatre General",
        price=Decimal("65.00"),
        capacity=100,
        numbered=False,
    )

    zone_3_1 = Zone(
        plan_id=plan_3.id,
        provider_zone_id="311",
        name="A42",
        price=Decimal("55.00"),
        capacity=2,
        numbered=True,
    )

    session.add_all([zone_1_1, zone_1_2, zone_1_3, zone_2_1, zone_2_2, zone_3_1])
    session.flush()

    return session


@pytest.fixture
def client(populated_db: Session):
    def _override_get_db():
        try:
            yield populated_db
        finally:
            pass

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as c:
        yield c


def test_search_events_success(client: TestClient):
    response = client.get("/search/")
    assert response.status_code == 200

    data = response.json()
    assert "data" in data
    assert "events" in data["data"]

    events = data["data"]["events"]
    print(data)

    assert len(events) == 2

    # Verify required fields
    for event in events:
        assert "id" in event
        assert "title" in event
        assert "start_date" in event
        assert "start_time" in event
        assert "end_date" in event
        assert "end_time" in event
        assert "min_price" in event
        assert "max_price" in event

    camela_event = next(e for e in events if e["title"] == "Camela en concierto")
    assert camela_event["min_price"] == "15.00"  
    assert camela_event["max_price"] == "30.00" 

    morancos_event = next(e for e in events if e["title"] == "Los Morancos")
    assert morancos_event["min_price"] == "65.00"  
    assert morancos_event["max_price"] == "75.00" 


def test_search_events_with_date_filters(client: TestClient):
    response = client.get("/search/?ends_at=2021-07-01T00:00:00")
    assert response.status_code == 200

    data = response.json()
    events = data["data"]["events"]

    assert len(events) == 1
    assert events[0]["title"] == "Camela en concierto"


    response = client.get("/search/?starts_at=2021-07-01T00:00:00")
    assert response.status_code == 200

    data = response.json()
    events = data["data"]["events"]


    assert len(events) == 1
    assert events[0]["title"] == "Los Morancos"


def test_search_events_with_date_range(client: TestClient):

    response = client.get(
        "/search/?starts_at=2021-06-01T00:00:00&ends_at=2021-07-31T23:59:59"
    )
    assert response.status_code == 200

    data = response.json()
    events = data["data"]["events"]


    assert len(events) == 2
    titles = [event["title"] for event in events]
    assert "Camela en concierto" in titles
    assert "Los Morancos" in titles


def test_search_events_invalid_date_range(client: TestClient):

    response = client.get(
        "/search/?starts_at=2021-07-01T00:00:00&ends_at=2021-06-01T00:00:00"
    )
    assert response.status_code == 400

    data = response.json()
    assert "error" in data
    assert data["error"]["code"] == "invalid_request"
    assert "ends_at must be greater than starts_at" in data["error"]["message"]


def test_search_events_no_online_events(client: TestClient):

    response = client.get(
        "/search/?starts_at=2021-02-01T00:00:00&ends_at=2021-02-28T23:59:59"
    )
    assert response.status_code == 200

    data = response.json()
    events = data["data"]["events"]


    assert len(events) == 0


def test_search_events_ordering(client: TestClient):
    response = client.get("/search/")
    assert response.status_code == 200

    data = response.json()
    events = data["data"]["events"]


    assert len(events) == 2
    assert events[0]["title"] == "Camela en concierto"  # 2021-06-30
    assert events[1]["title"] == "Los Morancos"  # 2021-07-31


def test_search_events_empty_result(client: TestClient):
    response = client.get("/search/?starts_at=2030-01-01T00:00:00")
    assert response.status_code == 200

    data = response.json()
    events = data["data"]["events"]


    assert len(events) == 0


def test_search_events_invalid_date_filter(client: "TestClient"):

    response = client.get("/search/?starts_at=not-a-date")
    assert response.status_code == 422 or response.status_code == 400

    data = response.json()
    assert "error" in data
    assert data["error"]["code"] == "invalid_request"
    assert (
        "Input should be a valid datetime or date, invalid character in year"
        in data["error"]["message"]
    )
    assert data["data"] is None


def test_search_events_excludes_ever_online(client: TestClient, db_plan_sold_out: Plan):
    response = client.get("/search/")
    assert response.status_code == 200

    data = response.json()
    events = data["data"]["events"]

    for event in events:
        assert event["title"] != "Test Base Plan"

