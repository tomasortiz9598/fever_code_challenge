from db.models.base_plan import BasePlan
from db.models.plan import Plan
from db.models.zone import Zone
from ingest.worker.worker import _upsert_base_plan

from sqlalchemy.orm import Session

def test_handle_message_inserts_data(session: Session) -> None:
    payload = {
        "provider_base_plan_id": "322",
        "title": "Pantomima Full",
        "sell_mode_online": True,
        "organizer_company_id": "2",
        "plans": [
            {
                "provider_plan_id": "1642",
                "starts_at": "2021-02-10T20:00:00+00:00",
                "ends_at": "2021-02-10T21:30:00+00:00",
                "sell_from": "2021-01-01T00:00:00+00:00",
                "sell_to": "2021-02-09T19:50:00+00:00",
                "ever_online": False,
                "zones": [
                    {
                        "provider_zone_id": "311",
                        "name": "A42",
                        "price": "55.00",
                        "capacity": 2,
                        "numbered": True,
                    }
                ],
            },
            {
                "provider_plan_id": "1643",
                "starts_at": "2021-02-11T20:00:00+00:00",
                "ends_at": "2021-02-11T21:30:00+00:00",
                "sell_from": "2021-01-01T00:00:00+00:00",
                "sell_to": "2021-02-10T19:50:00+00:00",
                "ever_online": False,
                "zones": [
                    {
                        "provider_zone_id": "311",
                        "name": "A42",
                        "price": "55.00",
                        "capacity": 2,
                        "numbered": True,
                    }
                ],
            },
        ],
    }

    # Call handle_message without passing db_session, so the decorator injects it
    _upsert_base_plan(session=session, payload=payload)

    # Query for all base plans
    base_plans = session.query(BasePlan).all()
    print("Base plans in DB:", base_plans)
    assert len(base_plans) == 1
    bp = base_plans[0]
    assert bp.title == "Pantomima Full"
    assert bp.sell_mode_online is True
    assert bp.organizer_company_id == "2"

    # Query for plans related to the base plan
    plans = session.query(Plan).filter_by(base_plan_id=bp.id).all()
    assert len(plans) == 2
    plan_ids = set()
    for plan in plans:
        assert plan.provider_plan_id in ["1642", "1643"]
        plan_ids.add(plan.provider_plan_id)
        if plan.provider_plan_id == "1642":
            assert str(plan.starts_at).startswith("2021-02-10")
            assert str(plan.ends_at).startswith("2021-02-10")
            assert plan.ever_online is False
        if plan.provider_plan_id == "1643":
            assert str(plan.starts_at).startswith("2021-02-11")
            assert str(plan.ends_at).startswith("2021-02-11")
            assert plan.ever_online is False

    # Check zones for each plan
    for plan in plans:
        zones = session.query(Zone).filter_by(plan_id=plan.id).all()
        assert len(zones) == 1
        zone = zones[0]
        assert zone.provider_zone_id == "311"
        assert zone.name == "A42"
        assert str(zone.price) == "55.00"
        assert zone.capacity == 2
        assert zone.numbered is True
