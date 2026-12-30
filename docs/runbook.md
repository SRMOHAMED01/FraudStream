# Runbook

## Check the local stack

```sh
docker compose -f infra/compose.yml ps -a
docker compose -f infra/compose.yml logs --tail=100 kafka-init evidence-schema jobmanager taskmanager projector evidence api
```

The topic initializer and evidence migration should exit successfully. The [Flink dashboard](http://localhost:8081) should show an active job and completed checkpoints. The API readiness endpoint at `http://localhost:8000/health/ready` checks the serving and evidence tables. Kafka listens on port 29092 for host clients.

## Check evidence and evaluation

The **Evaluation** tab compares persisted scores with separately generated labels. The evaluation API accepts an `as_of` timestamp with a UTC offset and includes decisions and labels available by that cutoff. Missing or conflicting labels are counted separately.

Reconciliation is asynchronous. Recheck an unresolved input after both the projector and evidence consumer have caught up. Kafka topic, partition and offset identify the original payment in archival records. The archive retains malformed payload bytes for synthetic debugging. Its offsets are scoped to one broker lifetime. Use separate volumes for tests that replace the broker.

PostgreSQL applies the SQL migrations on initial volume creation. The evidence migration also runs when Compose starts so an existing serving volume can be upgraded. Use `docker compose -f infra/compose.yml down` to stop the demo and preserve its volumes.

## Test checkpoint recovery

With a dedicated local stack running, set `FRAUDSTREAM_TEST_RESTART=1` and run `python -m pytest -q tests/e2e --run-live`. This waits for a completed checkpoint, restarts the TaskManager, and confirms the next payment still sees the previous account activity. Expect a brief processing interruption when this test restarts the worker.

The evidence and serving consumers commit Kafka offsets after PostgreSQL commits. If either service loses its connection between those commits, Kafka can redeliver the record. The database keys keep the archive and serving tables idempotent.

## Investigate unusual results

- Inspect the invalid and late topics for rejected inputs, and check `projection_conflicts` for a mismatch detected in PostgreSQL.
- Review service logs if unresolved inputs or unprojected decisions persist.
- If a case update returns HTTP 409, reload the case to obtain its current status and version.
