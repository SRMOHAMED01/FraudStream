# Runbook

## Check the local stack

```sh
docker compose -f infra/compose.yml ps -a
docker compose -f infra/compose.yml logs --tail=100 kafka-init jobmanager taskmanager projector api
```

The topic initializer should exit successfully. Flink should show an active job and completed checkpoints. The API readiness endpoint at `http://localhost:8000/health/ready` checks access to the serving schema. Kafka listens on port 29092 for clients on the host.

## PostgreSQL initialization

Postgres applies the files in `db/migrations/` when its volume is first initialized. If you are upgrading from an earlier FraudStream checkout, check which migrations your existing local volume contains before applying any missing migrations. The Compose database is intended for synthetic demo data.

## Investigate unusual results

- Missing decisions can originate at validation, the event-time watermark, or the projector. Use Kafka source topic, partition and offset from the rejection message to trace the original event.
- Check `projection_conflicts` for hash mismatches detected at the database boundary. A repeat delivery with identical decision content keeps the existing decision and case.
- If the database is unavailable, inspect projector logs and wait for PostgreSQL readiness. The projector commits the Kafka offset after PostgreSQL succeeds, allowing redelivery on failure.
- A stale case update returns HTTP 409. Reload the case to get its current status and version.
