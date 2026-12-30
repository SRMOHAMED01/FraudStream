from __future__ import annotations

import json


def new_consumer(brokers, group_id):
    from confluent_kafka import Consumer

    return Consumer({
        "bootstrap.servers": brokers,
        "group.id": group_id,
        "enable.auto.commit": False,
        "enable.auto.offset.store": False,
        "auto.offset.reset": "earliest",
    })


def consume(consumer, topics, poll_timeout_ms, persist):
    try:
        consumer.subscribe(topics)
        while True:
            message = consumer.poll(timeout=poll_timeout_ms / 1000)
            if message is None:
                continue
            if message.error():
                raise RuntimeError(message.error())

            position = {"topic": message.topic(), "partition": message.partition(), "offset": message.offset()}
            persist(message.value(), position)
            for partition in consumer.commit(message=message, asynchronous=False):
                if partition.error is not None:
                    raise RuntimeError(partition.error)
    except KeyboardInterrupt:
        return
    finally:
        consumer.close()


class ProjectionConsumer:
    def __init__(self, settings, repository):
        self.settings = settings
        self.repository = repository

    def run(self):
        def project(payload, position):
            self.repository.apply(json.loads(payload), position)

        consume(new_consumer(self.settings.brokers, self.settings.group_id),
                [self.settings.topic], self.settings.poll_timeout_ms, project)
