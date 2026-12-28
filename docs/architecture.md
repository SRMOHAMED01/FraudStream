# Architecture

FraudStream: Kafka (raw/scored/invalid/late/labels) → Flink (validate, event-time, state, score) → Kafka scored → Projector → PostgreSQL serving → API/UI. Lakehouse (Iceberg/MinIO) + dbt/Airflow for analytics. No distributed transactions; at-least-once + idempotent projection.
