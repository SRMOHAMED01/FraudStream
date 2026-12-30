from __future__ import annotations

import json

from confluent_kafka import Consumer


class ProjectionConsumer:
    def __init__(self, settings, repository):
        self.settings = settings
        self.repository = repository
        self.consumer = Consumer({
            "bootstrap.servers": settings.brokers,
            "group.id": settings.group_id,
            "enable.auto.commit": False,
            "enable.auto.offset.store": False,
            "auto.offset.reset": "earliest",
        })

    def run(self):
        self.consumer.subscribe([self.settings.topic])
        try:
            while True:
                message = self.consumer.poll(timeout=self.settings.poll_timeout_ms / 1000)
                if message is None:
                    continue
                if message.error():
                    raise RuntimeError(message.error())

                decision = json.loads(message.value().decode("utf-8"))
                position = {
                    "topic": message.topic(),
                    "partition": message.partition(),
                    "offset": message.offset(),
                }
                result = self.repository.apply(decision, position)
                if result.status == "CONFLICT":
                    # Conflict is durable but Kafka can advance after explicit conflict recording.
                    pass
                self.consumer.store_offsets(message=message)
                self.consumer.commit(message=message, asynchronous=False)
        except KeyboardInterrupt:
            pass
        finally:
            self.consumer.close()


def run(consumer, repository):
    for msg in consumer:
        repository.apply(msg, None)
