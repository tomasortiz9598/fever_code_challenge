from __future__ import annotations

from typing import List, Tuple

from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from db.models.base_plan import BasePlan
from db.models.plan import Plan
from db.models.zone import Zone
from ingest.models import BasePlanIn


def bulk_upsert(session: Session, base_plans: List[BasePlanIn]) -> Tuple[int, int, int]:
    """
    Upsert BasePlans, Plans y Zones.
    """
    if not base_plans:
        return 0, 0, 0

    deduplicated_bps = _deduplicate_base_plans(base_plans)

    base_plan_map = _upsert_base_plans(session, deduplicated_bps)

    plan_map = _upsert_plans(session, deduplicated_bps, base_plan_map)

    zones_inserted = _upsert_zones(session, deduplicated_bps, plan_map, base_plan_map)

    session.commit()

    return len(base_plan_map), len(plan_map), zones_inserted


def _deduplicate_base_plans(base_plans: List[BasePlanIn]) -> List[BasePlanIn]:
    seen = {}
    for bp in base_plans:
        seen[bp.provider_base_plan_id] = bp
    return list(seen.values())


def _upsert_base_plans(session: Session, base_plans: List[BasePlanIn]) -> dict:
    if not base_plans:
        return {}

    base_plan_data = [
        {
            "provider_base_plan_id": bp.provider_base_plan_id,
            "title": bp.title,
            "sell_mode_online": bp.sell_mode_online,
            "organizer_company_id": bp.organizer_company_id,
        }
        for bp in base_plans
    ]

    stmt = insert(BasePlan).values(base_plan_data)
    upsert_stmt = stmt.on_conflict_do_update(
        index_elements=[BasePlan.provider_base_plan_id],
        set_={
            "title": stmt.excluded.title,
            "sell_mode_online": stmt.excluded.sell_mode_online,
            "organizer_company_id": stmt.excluded.organizer_company_id,
        },
    ).returning(BasePlan.id, BasePlan.provider_base_plan_id)

    result = session.execute(upsert_stmt).all()
    return {row.provider_base_plan_id: row.id for row in result}


def _upsert_plans(
    session: Session, base_plans: List[BasePlanIn], base_plan_map: dict
) -> dict:
    plan_data = []
    plan_keys = set()

    for bp in base_plans:
        base_plan_id = base_plan_map.get(bp.provider_base_plan_id)
        if not base_plan_id:
            continue

        for plan in bp.plans:
            key = (base_plan_id, plan.provider_plan_id)
            if key in plan_keys:
                continue

            plan_keys.add(key)
            plan_data.append(
                {
                    "base_plan_id": base_plan_id,
                    "provider_plan_id": plan.provider_plan_id,
                    "starts_at": plan.starts_at,
                    "ends_at": plan.ends_at,
                    "sell_from": plan.sell_from,
                    "sell_to": plan.sell_to,
                    "ever_online": plan.ever_online,
                }
            )

    if not plan_data:
        return {}

    stmt = insert(Plan).values(plan_data)
    upsert_stmt = stmt.on_conflict_do_update(
        index_elements=[Plan.base_plan_id, Plan.provider_plan_id],
        set_={
            "starts_at": stmt.excluded.starts_at,
            "ends_at": stmt.excluded.ends_at,
            "sell_from": stmt.excluded.sell_from,
            "sell_to": stmt.excluded.sell_to,
            "ever_online": stmt.excluded.ever_online,
        },
    ).returning(Plan.id, Plan.base_plan_id, Plan.provider_plan_id)

    result = session.execute(upsert_stmt).all()
    return {(row.base_plan_id, row.provider_plan_id): row.id for row in result}


def _upsert_zones(
    session: Session, base_plans: List[BasePlanIn], plan_map: dict, base_plan_map: dict
) -> int:
    zone_data = []
    zone_keys = set()

    for bp in base_plans:
        base_plan_id = base_plan_map.get(bp.provider_base_plan_id)
        if not base_plan_id:
            continue

        for plan in bp.plans:
            plan_key = (base_plan_id, plan.provider_plan_id)
            plan_id = plan_map.get(plan_key)
            if not plan_id:
                continue

            for zone in plan.zones:
                key = (plan_id, zone.provider_zone_id, zone.numbered)
                if key in zone_keys:
                    continue

                zone_keys.add(key)
                zone_data.append(
                    {
                        "plan_id": plan_id,
                        "provider_zone_id": zone.provider_zone_id,
                        "name": zone.name,
                        "price": zone.price,
                        "capacity": zone.capacity,
                        "numbered": zone.numbered,
                    }
                )

    if not zone_data:
        return 0

    stmt = insert(Zone).values(zone_data)
    upsert_stmt = stmt.on_conflict_do_update(
        constraint="uq_zone_per_plan",
        set_={
            "name": stmt.excluded.name,
            "price": stmt.excluded.price,
            "capacity": stmt.excluded.capacity,
        },
    )

    result = session.execute(upsert_stmt)
    return result.rowcount


def bulk_upsert_base_plans(
    session: Session, base_plans: List[BasePlanIn]
) -> Tuple[int, int, int]:
    try:
        return bulk_upsert(session, base_plans)
    except Exception:
        session.rollback()
        raise
