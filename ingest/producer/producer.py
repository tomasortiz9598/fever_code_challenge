import json
import os
import time
import traceback
from datetime import date, datetime
from decimal import Decimal

from ingest.producer.providers.provider import Provider
from ingest.rabbit import Publisher

QUEUE_NAME = os.getenv("RABBITMQ_QUEUE", "baseplans")
INTERVAL = int(os.getenv("FETCH_INTERVAL_SECONDS", "60"))


class CustomJSONEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, (datetime, date)):
            return obj.isoformat()
        if isinstance(obj, Decimal):
            return str(obj)
        return super().default(obj)


def main():
    provider = Provider(url=os.getenv("PROVIDER_URL"))
    backoff = 5
    pub = Publisher(QUEUE_NAME)
    try:
        while True:
            try:
                if not pub.is_queue_empty():
                    print("Queue is not empty, skipping publish cycle")
                    time.sleep(INTERVAL)
                    continue

                print("Fetching baseplans", flush=True)
                baseplans = provider.fetch_base_plans()  # sync wrapper
                for bp in baseplans:
                    pub.publish_json(json.dumps(bp.model_dump(), cls=CustomJSONEncoder))

                print(f"Published {len(baseplans)} baseplans", flush=True)
                backoff = 5
            except Exception:
                traceback.print_exc()
                time.sleep(backoff)
                backoff = min(backoff * 2, 60)
                continue
            time.sleep(INTERVAL)
    finally:
        pub.close()


if __name__ == "__main__":
    print("Starting producer", flush=True)
    try:
        main()
    except Exception as e:
        print(f"Producer error: {e}")
        traceback.print_exc()
        raise e
