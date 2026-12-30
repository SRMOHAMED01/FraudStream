import os
from pathlib import Path

import yaml
from kafka.admin import KafkaAdminClient, NewTopic

CONFIG_PATH = Path(os.getenv("TOPICS_CONFIG", "/app/config/topics.yaml"))
BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")


def load_topics():
    with CONFIG_PATH.open("r", encoding="utf-8") as stream:
        config = yaml.safe_load(stream) or {}
    topics = config.get("topics")
    if not isinstance(topics, list):
        raise SystemExit("topics.yaml must contain a 'topics' list")

    normalized = {}
    for topic in topics:
        name = topic.get("name")
        if not name:
            raise SystemExit("Every topic must have a name")
        partitions = int(topic.get("partitions", 3))
        replication = int(topic.get("replication_factor", 1))
        retention_ms = int(topic.get("retention_ms", 604800000))
        if partitions < 1 or replication < 1:
            raise SystemExit(f"Invalid Kafka configuration for {name}")
        normalized[name] = (partitions, replication, retention_ms)
    return normalized


def main():
    desired = load_topics()
    admin = KafkaAdminClient(
        bootstrap_servers=BOOTSTRAP_SERVERS,
        client_id="fraudstream-topic-init",
        request_timeout_ms=15000,
    )

    existing = set(admin.list_topics())
    to_create = []
    for name, (partitions, replication, retention_ms) in desired.items():
        if name in existing:
            continue
        to_create.append(NewTopic(
            name=name,
            num_partitions=partitions,
            replication_factor=replication,
            topic_configs={"retention.ms": str(retention_ms)},
        ))

    if to_create:
        created = admin.create_topics(to_create, validate_only=False)
        failures = [(topic, code) for topic, code, *_ in created.topic_errors if code not in (0, 36)]
        if failures:
            raise SystemExit(f"Failed to create topics: {failures}")

    print("FraudStream topics ready:", ", ".join(sorted(existing | set(desired))))


if __name__ == "__main__":
    main()
