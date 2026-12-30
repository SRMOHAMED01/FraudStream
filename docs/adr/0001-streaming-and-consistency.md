# Streaming and consistency

Kafka carries synthetic events between the generator, Flink and the PostgreSQL projector. Flink validates records before they contribute to per-partition event-time watermarks. Malformed records cannot advance those watermarks, and partitions without valid activity can be marked idle. Flink then checks for late arrivals and keeps a rolling per-account history. Decisions are provisional. A valid event scored before an earlier event arrives keeps its original score.

Flink's Kafka sinks deliver at least once. The projector commits the decision and its case in the same PostgreSQL transaction and then commits the Kafka offset. Repeated input with the same identity and hashes has one durable effect. A mismatch records a conflict for investigation.

The account state deduplication window uses processing-time expiry. PostgreSQL independently checks transaction identity across accounts and retains decision identities for durable replay protection. This deployment uses a single broker and local checkpoints.

An independent Kafka consumer saves original payloads and broker coordinates in PostgreSQL. Reports reconcile inputs with archived outputs and compare persisted decisions with synthetic labels available at a cutoff. Scoring and case creation do not depend on the evidence consumer. A separate lakehouse and offline scoring recomputation are future extensions.
