from datetime import datetime, timezone
from decimal import Decimal

from ingest.producer.providers.xml_document import XMLDocument

XML1 = """<?xml version="1.0" encoding="UTF-8"?>
<planList xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" version="1.0" xsi:noNamespaceSchemaLocation="planList.xsd">
   <output>
      <base_plan base_plan_id="291" sell_mode="online" title="Camela en concierto">
         <plan plan_start_date="2021-06-30T21:00:00" plan_end_date="2021-06-30T22:00:00" plan_id="291" sell_from="2020-07-01T00:00:00" sell_to="2021-06-30T20:00:00" sold_out="false">
            <zone zone_id="40" capacity="240" price="20.00" name="Platea" numbered="true" />
            <zone zone_id="38" capacity="50" price="15.00" name="Grada 2" numbered="false" />
            <zone zone_id="30" capacity="90" price="30.00" name="A28" numbered="true" />
         </plan>
      </base_plan>
      <base_plan base_plan_id="1591" sell_mode="online" organizer_company_id="1" title="Los Morancos">
         <plan plan_start_date="2021-07-31T20:00:00" plan_end_date="2021-07-31T21:20:00" plan_id="1642" sell_from="2021-06-26T00:00:00" sell_to="2021-07-31T19:50:00" sold_out="false">
            <zone zone_id="186" capacity="0" price="75.00" name="Amfiteatre" numbered="true" />
            <zone zone_id="186" capacity="14" price="65.00" name="Amfiteatre" numbered="false" />
         </plan>
      </base_plan>
      <base_plan base_plan_id="444" sell_mode="offline" organizer_company_id="1" title="Tributo a Juanito Valderrama">
         <plan plan_start_date="2021-09-31T20:00:00" plan_end_date="2021-09-31T21:00:00" plan_id="1642" sell_from="2021-02-10T00:00:00" sell_to="2021-09-31T19:50:00" sold_out="false">
            <zone zone_id="7" capacity="22" price="65.00" name="Amfiteatre" numbered="false" />
         </plan>
      </base_plan>
   </output>
</planList>
"""

XML2 = """<?xml version="1.0" encoding="UTF-8"?>
<planList xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" version="1.0" xsi:noNamespaceSchemaLocation="planList.xsd">
   <output>
      <base_plan base_plan_id="291" sell_mode="online" title="Camela en concierto">
         <plan plan_start_date="2021-06-30T21:00:00" plan_end_date="2021-06-30T21:30:00" plan_id="291" sell_from="2020-07-01T00:00:00" sell_to="2021-06-30T20:00:00" sold_out="false">
            <zone zone_id="40" capacity="200" price="20.00" name="Platea" numbered="true" />
            <zone zone_id="38" capacity="0" price="15.00" name="Grada 2" numbered="false" />
            <zone zone_id="30" capacity="80" price="30.00" name="A28" numbered="true" />
         </plan>
      </base_plan>
      <base_plan base_plan_id="1591" sell_mode="online" organizer_company_id="1" title="Los Morancos">
         <plan plan_start_date="2021-07-31T20:00:00" plan_end_date="2021-07-31T21:00:00" plan_id="1642" sell_from="2021-06-26T00:00:00" sell_to="2021-07-31T19:50:00" sold_out="false">
            <zone zone_id="186" capacity="0" price="75.00" name="Amfiteatre" numbered="true" />
            <zone zone_id="186" capacity="12" price="65.00" name="Amfiteatre" numbered="false" />
         </plan>
      </base_plan>
      <base_plan base_plan_id="444" sell_mode="offline" organizer_company_id="1" title="Tributo a Juanito Valderrama">
         <plan plan_start_date="2021-09-31T20:00:00" plan_end_date="2021-09-31T20:00:00" plan_id="1642" sell_from="2021-02-10T00:00:00" sell_to="2021-09-31T19:50:00" sold_out="false">
            <zone zone_id="7" capacity="22" price="65.00" name="Amfiteatre" numbered="false" />
         </plan>
      </base_plan>
   </output>
</planList>
"""

XML3 = """<?xml version="1.0" encoding="UTF-8"?>
<planList xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" version="1.0" xsi:noNamespaceSchemaLocation="planList.xsd">
   <output>
      <base_plan base_plan_id="291" sell_mode="online" title="Camela en concierto">
         <plan plan_start_date="2021-06-30T21:00:00" plan_end_date="2021-06-30T22:00:00" plan_id="291" sell_from="2020-07-01T00:00:00" sell_to="2021-06-30T20:00:00" sold_out="false">
            <zone zone_id="40" capacity="243" price="20.00" name="Platea" numbered="true" />
            <zone zone_id="38" capacity="100" price="15.00" name="Grada 2" numbered="false" />
            <zone zone_id="30" capacity="90" price="30.00" name="A28" numbered="true" />
         </plan>
      </base_plan>
      <base_plan base_plan_id="322" sell_mode="online" organizer_company_id="2" title="Pantomima Full">
         <plan plan_start_date="2021-02-10T20:00:00" plan_end_date="2021-02-10T21:30:00" plan_id="1642" sell_from="2021-01-01T00:00:00" sell_to="2021-02-09T19:50:00" sold_out="false">
            <zone zone_id="311" capacity="2" price="55.00" name="A42" numbered="true" />
         </plan>
         <plan plan_start_date="2021-02-11T20:00:00" plan_end_date="2021-02-11T21:30:00" plan_id="1643" sell_from="2021-01-01T00:00:00" sell_to="2021-02-10T19:50:00" sold_out="false">
            <zone zone_id="311" capacity="2" price="55.00" name="A42" numbered="true" />
         </plan>
      </base_plan>
      <base_plan base_plan_id="1591" sell_mode="online" organizer_company_id="1" title="Los Morancos">
         <plan plan_start_date="2021-07-31T20:00:00" plan_end_date="2021-07-31T21:00:00" plan_id="1642" sell_from="2021-06-26T00:00:00" sell_to="2021-07-31T19:50:00" sold_out="false">
            <zone zone_id="186" capacity="2" price="75.00" name="Amfiteatre" numbered="true" />
            <zone zone_id="186" capacity="16" price="65.00" name="Amfiteatre" numbered="false" />
         </plan>
      </base_plan>
   </output>
</planList>
"""


def dt(s):
    # Helper to parse ISO string to UTC datetime
    return (
        datetime.fromisoformat(s).replace(tzinfo=timezone.utc)
        if "T" in s
        else datetime.fromisoformat(s)
    )


def test_parse_xml_document_basic():
    doc = XMLDocument(XML1)
    baseplans = doc.to_base_plans()
    assert len(baseplans) == 3

    # First base_plan
    bp = baseplans[0]
    assert bp.provider_base_plan_id == "291"
    assert bp.title == "Camela en concierto"
    assert bp.sell_mode_online is True
    assert len(bp.plans) == 1
    plan = bp.plans[0]
    assert plan.provider_plan_id == "291"
    assert plan.starts_at == dt("2021-06-30T21:00:00")
    assert plan.ends_at == dt("2021-06-30T22:00:00")
    assert len(plan.zones) == 3
    z = plan.zones[0]
    assert z.provider_zone_id == "40"
    assert z.name == "Platea"
    assert z.price == Decimal("20.00")
    assert z.capacity == 240
    assert z.numbered is True

    # Second base_plan
    bp2 = baseplans[1]
    assert bp2.provider_base_plan_id == "1591"
    assert bp2.title == "Los Morancos"
    assert bp2.sell_mode_online is True
    assert len(bp2.plans) == 1
    plan2 = bp2.plans[0]
    assert plan2.provider_plan_id == "1642"
    assert plan2.starts_at == dt("2021-07-31T20:00:00")
    assert plan2.ends_at == dt("2021-07-31T21:20:00")
    assert len(plan2.zones) == 2
    assert plan2.zones[0].provider_zone_id == "186"
    assert plan2.zones[0].capacity == 0
    assert plan2.zones[0].price == Decimal("75.00")
    assert plan2.zones[0].numbered is True
    assert plan2.zones[1].capacity == 14
    assert plan2.zones[1].numbered is False

    # Third base_plan (offline)
    bp3 = baseplans[2]
    assert bp3.provider_base_plan_id == "444"
    assert bp3.title == "Tributo a Juanito Valderrama"
    assert bp3.sell_mode_online is False
    assert len(bp3.plans) == 0  # Has invalid date 2021-09-31T19:50:00, so it's skipped


def test_parse_xml_document_different_values():
    doc = XMLDocument(XML2)
    baseplans = doc.to_base_plans()
    assert len(baseplans) == 3

    # Check first base_plan, first plan, first zone
    bp = baseplans[0]
    plan = bp.plans[0]
    z = plan.zones[0]
    assert z.provider_zone_id == "40"
    assert z.capacity == 200
    assert z.price == Decimal("20.00")
    assert z.numbered is True

    # Check zone with capacity 0
    z2 = plan.zones[1]
    assert z2.provider_zone_id == "38"
    assert z2.capacity == 0
    assert z2.price == Decimal("15.00")
    assert z2.numbered is False

    # Check last base_plan
    bp3 = baseplans[2]
    assert len(bp3.plans) == 0  # Has invalid date 2021-09-31T19:50:00, so it's skipped


def test_parse_xml_document_multiple_plans():
    doc = XMLDocument(XML3)
    baseplans = doc.to_base_plans()
    assert len(baseplans) == 3

    # base_plan 322 has two plans
    bp = [b for b in baseplans if b.provider_base_plan_id == "322"][0]
    assert bp.title == "Pantomima Full"
    assert bp.sell_mode_online is True
    assert len(bp.plans) == 2
    plan1 = bp.plans[0]
    plan2 = bp.plans[1]
    assert plan1.provider_plan_id == "1642"
    assert plan2.provider_plan_id == "1643"
    assert plan1.starts_at == dt("2021-02-10T20:00:00")
    assert plan2.starts_at == dt("2021-02-11T20:00:00")
    assert plan1.zones[0].provider_zone_id == "311"
    assert plan1.zones[0].capacity == 2
    assert plan1.zones[0].price == Decimal("55.00")


def test_parse_xml_document_missing_zone_fields():
    # Zone with missing name, price, capacity, numbered
    xml = """<?xml version="1.0" encoding="UTF-8"?>
    <planList>
      <output>
        <base_plan base_plan_id="1" sell_mode="online" title="Test">
          <plan plan_start_date="2022-01-01T10:00:00" plan_end_date="2022-01-01T12:00:00" plan_id="p1" sell_from="2022-01-01T10:00:00" sell_to="2022-01-02T12:00:00" sold_out="false">
            <zone zone_id="" />
            <zone />
          </plan>
        </base_plan>
      </output>
    </planList>
    """
    doc = XMLDocument(xml)
    baseplans = doc.to_base_plans()
    assert len(baseplans) == 1
    bp = baseplans[0]
    assert len(bp.plans) == 1
    plan = bp.plans[0]
    assert len(plan.zones) == 0


def test_parse_xml_document_missing_plan_id():
    # Plan without plan_id should be skipped
    xml = """<?xml version="1.0" encoding="UTF-8"?>
    <planList>
      <output>
        <base_plan base_plan_id="1" sell_mode="online" title="Test">
          <plan plan_start_date="2022-01-01T10:00:00" plan_end_date="2022-01-01T12:00:00" sell_from="2022-01-01T10:00:00" sell_to="2022-01-02T12:00:00" sold_out="false">
            <zone zone_id="1" />
          </plan>
          <plan plan_id="p2" plan_start_date="2022-01-02T10:00:00" plan_end_date="2022-01-02T12:00:00" sell_from="2022-01-01T10:00:00" sell_to="2022-01-02T12:00:00" sold_out="false">
            <zone zone_id="2" />
          </plan>
        </base_plan>
      </output>
    </planList>
    """
    doc = XMLDocument(xml)
    baseplans = doc.to_base_plans()
    assert len(baseplans) == 1
    bp = baseplans[0]
    assert len(bp.plans) == 1
    assert bp.plans[0].provider_plan_id == "p2"


def test_parse_xml_document_invalid_dates():
    # Plan with invalid dates should be skipped
    xml = """<?xml version="1.0" encoding="UTF-8"?>
    <planList>
      <output>
        <base_plan base_plan_id="1" sell_mode="online" title="Test">
          <plan plan_id="p1" plan_start_date="notadate" plan_end_date="2022-01-01T12:00:00">
            <zone zone_id="1" />
          </plan>
          <plan plan_id="p2" plan_start_date="2022-01-02T10:00:00" plan_end_date="">
            <zone zone_id="2" />
          </plan>
          <plan plan_id="p3" plan_start_date="2022-01-03T10:00:00" plan_end_date="2022-01-03T12:00:00">
            <zone zone_id="3" />
          </plan>
        </base_plan>
      </output>
    </planList>
    """
    doc = XMLDocument(xml)
    baseplans = doc.to_base_plans()
    assert len(baseplans) == 1
    bp = baseplans[0]
    assert len(bp.plans) == 0


def test_parse_xml_document_empty():
    xml = """<?xml version="1.0" encoding="UTF-8"?><planList></planList>"""
    doc = XMLDocument(xml)
    baseplans = doc.to_base_plans()
    assert baseplans == []
