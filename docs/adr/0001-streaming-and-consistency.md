# Streaming and consistency

Kafka carries synthetic events between the generator, Flink and the PostgreSQL projector. Flink uses event-time watermarks to identify late arrivals and keeps a rolling per-account history. Decisions are provisional. A valid event scored before an earlier event arrives keeps its original score.

Flink's Kafka sinks deliver at least once. The projector commits the decision and its case in the same PostgreSQL transaction and then commits the Kafka offset. Repeated input with the same identity and hashes has one durable effect. A mismatch records a conflict for investigation.

The account state deduplication window uses processing-time expiry. PostgreSQL independently checks transaction identity across accounts and retains decision identities for durable replay protection. This deployment uses a single broker and local checkpoints. A separate lakehouse and replay evaluation job are future extensions.
