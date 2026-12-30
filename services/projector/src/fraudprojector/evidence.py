import os

import psycopg

from .consumer import consume, new_consumer
from .settings import ProjectorSettings

TOPICS = [
    "fraud.transactions.raw.v1",
    "fraud.transactions.scored.v1",
    "fraud.transactions.invalid.v1",
    "fraud.transactions.late.v1",
    "fraud.labels.v1",
]


class EvidenceStore:
    def __init__(self, dsn):
        self.dsn = dsn

    def append(self, payload, position):
        with psycopg.connect(self.dsn, connect_timeout=3) as connection:
            connection.execute(
                """
                INSERT INTO stream_evidence (topic, partition_id, message_offset, payload_bytes, document)
                VALUES (%s, %s, %s, %s, decode_evidence(%s))
                ON CONFLICT (topic, partition_id, message_offset) DO NOTHING
                """,
                (position["topic"], position["partition"], position["offset"], payload, payload),
            )


def main():
    settings = ProjectorSettings()
    group = os.getenv("EVIDENCE_GROUP_ID", "fraudstream-evidence-v1")
    consume(new_consumer(settings.brokers, group), TOPICS, settings.poll_timeout_ms, EvidenceStore(settings.dsn).append)


if __name__ == "__main__":
    main()
