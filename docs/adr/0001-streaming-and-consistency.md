# ADR 0001 — Streaming and consistency

Context: need low-latency fraud scoring with auditability. Decision: Flink over Spark for streaming; Iceberg over Delta for lakehouse; at-least-once delivery with idempotent PostgreSQL projection; Redis deferred. Consequences: visibility latency tied to checkpoints; exactly-once Kafka deferred to M9.
