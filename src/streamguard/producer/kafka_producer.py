"""Kafka producer for publishing synthetic transaction events."""

import json
from typing import Any

from confluent_kafka import Producer

from streamguard.producer.events import TransactionEvent


class TransactionKafkaProducer:
    """Publish validated transaction events to a Kafka-compatible broker."""

    def __init__(
        self,
        bootstrap_servers: str = "localhost:19092",
        topic: str = "transactions",
    ) -> None:
        self.topic = topic

        self.producer = Producer(
            {
                "bootstrap.servers": bootstrap_servers,
                "client.id": "streamguard-transaction-producer",
            }
        )

        self.delivered_count = 0
        self.delivery_errors: list[str] = []

    def _on_delivery(self, error: Any, message: Any) -> None:
        """Handle asynchronous message delivery results."""

        if error is not None:
            self.delivery_errors.append(str(error))
            print(f"Delivery failed: {error}")
            return

        self.delivered_count += 1

        print(
            f"Delivered event to "
            f"{message.topic()} "
            f"[partition {message.partition()}] "
            f"at offset {message.offset()}"
        )

    def publish(self, event: TransactionEvent) -> None:
        """Serialize and publish one transaction event."""

        payload = event.model_dump(mode="json")

        message_value = json.dumps(payload).encode("utf-8")
        message_key = event.customer_id.encode("utf-8")

        while True:
            try:
                self.producer.produce(
                    topic=self.topic,
                    key=message_key,
                    value=message_value,
                    callback=self._on_delivery,
                )
                break
            except BufferError:
                self.producer.poll(1)

        self.producer.poll(0)

    def close(self) -> None:
        """Flush pending messages and verify delivery results."""

        remaining = self.producer.flush(timeout=10)

        if remaining > 0:
            raise TimeoutError(f"{remaining} messages were not delivered before timeout")

        if self.delivery_errors:
            raise RuntimeError(f"{len(self.delivery_errors)} message deliveries failed")

        print(f"Producer closed. Successfully delivered: {self.delivered_count}")
