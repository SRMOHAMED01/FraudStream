# Runbook

## Check the local stack

```sh
docker compose -f infra/compose.yml ps -a
docker compose -f infra/compose.yml logs --tail=100 kafka-init evidence-schema jobmanager taskmanager projector evidence api
```

The topic initializer and evidence migration should exit successfully. The [Flink dashboard](http://localhost:8081) should show an active job and completed checkpoints. The API readiness endpoint at `http://localhost:8000/health/ready` checks the serving and evidence tables. Kafka listens on port 29092 for host clients.

## Check evidence and evaluation

The **Rule evaluation** view compares persisted scores with separately generated labels. The evaluation API accepts an `as_of` timestamp with a UTC offset and includes decisions and labels available by that cutoff. Missing or conflicting labels are counted separately.

Reconciliation is asynchronous. Recheck an unresolved input after both the projector and evidence consumer have caught up. Kafka topic, partition and offset identify the original payment in archival records. The archive retains malformed payload bytes for synthetic debugging. Its offsets are scoped to one broker lifetime. Use separate volumes for tests that replace the broker.

PostgreSQL applies the SQL migrations on initial volume creation. The evidence migration also runs when Compose starts so an existing serving volume can be upgraded. Use `docker compose -f infra/compose.yml down` to stop the demo and preserve its volumes.

## Test checkpoint recovery

With a dedicated local stack running, set `FRAUDSTREAM_TEST_RESTART=1` and run `python -m pytest -q tests/e2e --run-live`. This waits for a completed checkpoint, restarts the TaskManager, and confirms the next payment still sees the previous account activity. Expect a brief processing interruption when this test restarts the worker.

Flink spreads retries over a rolling five-minute window with five seconds between attempts. A short worker outage can recover from a checkpoint without spending a fixed lifetime retry budget.

The evidence and serving consumers commit Kafka offsets after PostgreSQL commits. If either service loses its connection between those commits, Kafka can redeliver the record. The database keys keep the archive and serving tables idempotent.

## Investigate unusual results

- Inspect the invalid and late topics for rejected inputs, and check `projection_conflicts` for a mismatch detected in PostgreSQL.
- Review service logs if unresolved inputs or unprojected decisions persist.
- If a case update returns HTTP 409, reload the case to obtain its current status and version.

## Historical snapshots

The history service exports evidence and decisions together in a repeatable-read PostgreSQL transaction. It converts both datasets to compressed Parquet and queries the decision file with DuckDB. The API reads the latest completed manifest from a read-only mount. A failed export leaves the previous snapshot available.

The worker checks for updates once a minute and retains eight published snapshots in the `lake` volume. An unchanged evidence and decision count skips publication. This local snapshot store is intended for synthetic workloads. Its full refresh and local volume should be replaced with incremental ingestion and durable object storage before a larger deployment.

## Benchmark and deployment

`python -m benchmarks.capacity --count 500` sends a uniquely identifiable batch and reports persisted rows, observed throughput, and p50, p95 and p99 publish-to-database latency. Set `BENCHMARK_DSN` when the host database uses a custom port. Run benchmarks on a quiet demo stack so parallel test traffic does not affect the measurement.

The bootstrap service provisions separate roles for projection, evidence capture, API access, and history. The history role can only read its input tables. The API can read reports and update case status with an audit entry. Set the four role passwords, `POSTGRES_ADMIN_PASSWORD`, and `API_DEMO_TOKEN` in the environment or a root `.env` file. An existing PostgreSQL volume keeps its configured admin password until you rotate that role in PostgreSQL.

The Compose stack is for local use. A production rollout needs managed secrets, TLS, analyst identity and authorization, durable backups, monitoring, and broker and database redundancy.
