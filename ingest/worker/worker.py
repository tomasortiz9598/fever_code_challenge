import json
import os
import traceback

from sqlalchemy.orm import Session

from ingest.models import BasePlanIn
from ingest.rabbit import Consumer
from ingest.worker.bulk_upsert import bulk_upsert_base_plans

from db.db_session_creator import get_db_session_proxy

QUEUE_NAME = os.getenv("RABBITMQ_QUEUE", "baseplans")
PREFETCH = int(os.getenv("PREFETCH_COUNT", "1"))


def _upsert_base_plan(session: Session, payload: dict) -> None:
    print(f"Received message: {payload}", flush=True)
    bp = BasePlanIn.model_validate(payload)
    inserted_base_plans, inserted_plans, inserted_zones = bulk_upsert_base_plans(
        session=session, base_plans=[bp]
    )
    print(
        f"Upserted {inserted_base_plans} base plans, {inserted_plans} plans, {inserted_zones} zones",
        flush=True,
    )


def main() -> None:
    try:
        consumer = Consumer(QUEUE_NAME, prefetch=PREFETCH)

        def handle_message_with_session(payload: dict) -> None:
            session = get_db_session_proxy(create_engine=True)
            try:
                _upsert_base_plan(session=session, payload=payload)
            finally:
                session.close()

        consumer.consume_json(handle_message_with_session)
    except KeyboardInterrupt:
        print("Worker interrupted")
    except Exception as e:
        print(f"Worker error: {e}")
        traceback.print_exc()
        raise e


if __name__ == "__main__":
    main()
