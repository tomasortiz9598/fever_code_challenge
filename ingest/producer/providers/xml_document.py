import xmltodict
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import List, Dict, Any

from ingest.models import BasePlanIn, PlanIn, ZoneIn


def _to_bool(val: str | None) -> bool | None:
    if val is None:
        return None
    return val.strip().lower() in {"true", "1", "yes"}


def _to_int(val: str | None) -> int | None:
    if not val:
        return None
    try:
        v = int(val)
        return v if v >= 0 else None
    except ValueError:
        return None


def _to_decimal(val: str | None) -> Decimal:
    if not val:
        return Decimal("0")
    try:
        return Decimal(val)
    except (InvalidOperation, TypeError):
        return Decimal("0")


def _to_dt_utc(val: str | None) -> datetime:
    if not val:
        raise ValueError("Invalid datetime in feed: None")
    try:
        dt = datetime.fromisoformat(val)
    except ValueError:
        raise ValueError(
            f"Invalid datetime in feed: {val}"
        )  # TODO: better error handling. This is a critical error. If something happens here we should keep going, but we should log it.
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


class XMLDocument:
    def __init__(self, xml_text: str | bytes):
        if isinstance(xml_text, (bytes, bytearray)):
            xml_text = xml_text.decode("utf-8")
        self._data = xmltodict.parse(xml_text)

    def to_base_plans(self) -> List[BasePlanIn]:
        baseplans: List[BasePlanIn] = []
        

        root = self._data
        print(root)
        baseplans_data = root.get("planList", {})
        if not baseplans_data:
            return baseplans
        baseplans_data = baseplans_data.get("output", {}).get("base_plan")

        if not baseplans_data:
            return baseplans

        if not isinstance(baseplans_data, list):
            baseplans_data = [baseplans_data]
        for base_plan_data in baseplans_data:
            base_plan = self._base_plan(base_plan_data)
            if base_plan:
                baseplans.append(base_plan)
        return baseplans

    def _base_plan(self, data: Dict[str, Any]) -> BasePlanIn:
        # In the parsed JSON, all attributes are prefixed with '@'
        provider_base_plan_id = (data.get("@base_plan_id") or "").strip()
        title = (data.get("@title") or "Untitled").strip()
        sell_mode_online = (data.get("@sell_mode") or "").strip().lower() == "online"
        organizer_company_id = (data.get("@organizer_company_id") or "").strip()
        plans = self._plans(data)
        return BasePlanIn(
            provider_base_plan_id=provider_base_plan_id,
            title=title,
            sell_mode_online=sell_mode_online,
            organizer_company_id=organizer_company_id,
            plans=plans,
        )

    def _plans(self, data: Dict[str, Any]) -> List[PlanIn]:
        plans: List[PlanIn] = []
        plan_data = data.get("plan")
        if not plan_data:
            return plans

        if not isinstance(plan_data, list):
            plan_data = [plan_data]
        for plan_item in plan_data:
            plan = self._plan(plan_item)
            if plan:
                plans.append(plan)
        return plans

    def _plan(self, data: Dict[str, Any]) -> PlanIn | None:
        attrs = data
        pid = (attrs.get("@plan_id") or "").strip()
        if not pid:
            print("Skipping plan without plan_id")
            return None
        try:
            plan = PlanIn(
                provider_plan_id=pid,
                zones=self._zones(data),
                starts_at=_to_dt_utc(attrs.get("@plan_start_date")),
                ends_at=_to_dt_utc(attrs.get("@plan_end_date")),
                sell_from=_to_dt_utc(attrs.get("@sell_from")),
                sell_to=_to_dt_utc(attrs.get("@sell_to")),
                ever_online=_to_bool(attrs.get("@sold_out")) or False,
            )
        except ValueError as e:
            print(f"Skipping plan with invalid data (plan_id={pid}): {e}")
            return None
        return plan

    def _zones(self, data: Dict[str, Any]) -> List[ZoneIn]:
        zones: List[ZoneIn] = []
        zone_data = data.get("zone")
        if not zone_data:
            return zones

        if not isinstance(zone_data, list):
            zone_data = [zone_data]

        for zone_item in zone_data:
            if not zone_item:
                continue
            zone = self._zone(zone_item)
            if zone:
                zones.append(zone)
        return zones

    def _zone(self, data: Dict[str, Any]) -> ZoneIn | None:
        attrs = data
        provider_zone_id = (attrs.get("@zone_id", "") or "").strip()
        if not provider_zone_id:
            print("Skipping zone without zone_id")
            return None
        return ZoneIn(
            provider_zone_id=provider_zone_id,
            name=(attrs.get("@name") or "Unnamed").strip(),
            price=_to_decimal(attrs.get("@price")),
            capacity=_to_int(attrs.get("@capacity")),
            numbered=_to_bool(attrs.get("@numbered")),
        )
