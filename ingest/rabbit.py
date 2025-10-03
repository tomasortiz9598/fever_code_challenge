import json
import os
import traceback
from typing import Callable

import pika


def _conn_params() -> pika.URLParameters:
    url = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")
    return pika.URLParameters(url)


def declare_queue(
    ch: pika.adapters.blocking_connection.BlockingChannel, name: str
) -> None:
    ch.queue_declare(queue=name, durable=True, arguments={"x-queue-mode": "lazy"})


class Publisher:
    def __init__(self, queue_name: str) -> None:
        self.queue = queue_name
        self.conn = pika.BlockingConnection(_conn_params())
        self.ch = self.conn.channel()
        declare_queue(self.ch, self.queue)

    def publish_json(self, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.ch.basic_publish(
            exchange="",
            routing_key=self.queue,
            body=body,
            properties=pika.BasicProperties(
                content_type="application/json",
                delivery_mode=2,  # persistente
            ),
        )

    def is_queue_empty(self) -> bool:
        method = self.ch.queue_declare(queue=self.queue, passive=True)
        return method.method.message_count == 0

    def close(self) -> None:
        try:
            self.conn.close()
        except Exception:
            pass


class Consumer:
    def __init__(self, queue_name: str, prefetch: int = 1) -> None:
        self.queue = queue_name
        self.conn = pika.BlockingConnection(_conn_params())
        self.ch = self.conn.channel()
        declare_queue(self.ch, self.queue)
        self.ch.basic_qos(prefetch_count=prefetch)

    def consume_json(self, handler: Callable[dict, None]) -> None:
        def _cb(
            ch: pika.adapters.blocking_connection.BlockingChannel,
            method: pika.spec.Basic.Deliver,
            properties: pika.spec.BasicProperties,
            body: bytes,
        ) -> None:
            try:
                body_str = body.decode("utf-8")
                if body_str.startswith('"') and body_str.endswith('"'):
                    inner_json_str = json.loads(body_str)
                    payload = json.loads(inner_json_str)
                else:
                    payload = json.loads(body_str)
                handler(payload)
                ch.basic_ack(delivery_tag=method.delivery_tag)
            except Exception:
                traceback.print_exc()
                print("Error handling message; NACK requeue")
                ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

        self.ch.basic_consume(queue=self.queue, on_message_callback=_cb)
        self.ch.start_consuming()
