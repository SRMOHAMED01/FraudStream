# FraudStream — Completion Assessment and Execution Roadmap

## 1. Expert assessment

### Idea rating

| Dimension | Score / 10 | Assessment |
|---|---:|---|
| Fintech relevance | 9 | Realistic synthetic payment-fraud scenario covering ingestion, streaming state, serving, analytics, and operations. |
| Software architecture | 9 | Strong separation of hot and batch paths, versioned contracts, idempotent projection, reconciliation, and explicitly limited consistency guarantees. |
| Learning portfolio value | 10 | Covers Kafka, Flink, PostgreSQL, REST, lakehouse, dbt, orchestration, observability, CI, and recovery. |
| Fintech safety | 9 | Synthetic-only scope, no real banking claims, MAD minor units, auditability, and hash/conflict controls. |
| Execution readiness | 3 | The repository is mostly specifications and placeholders. It does not yet provide a working vertical slice. |

**Idea overall: 9.5/10.** The concept combines a realistic fintech hot path with an adversarial replay lab, deterministic evidence generation, and measurable consistency boundaries.

The 9.5-tier enhancement is:

- Add scenario replay by seed, pipeline version, and rules version.
- Compare online decisions with a future-independent offline recomputation.
- Record injected duplicate, conflict, late, malformed, and outage evidence.
- Produce one reproducible evidence bundle suitable for engineering review, DQ analysis, and architecture validation.

### Project completion estimate

Evidence:

- `FILE_CATALOG.json` lists 97 target files: 10 marked as starter-provided and 87 as not implemented.
- The starter count is **only 10.3%** of the target catalogue.
- Four JSON contracts, one rules file, two SQL migrations, core Compose, and the reference oracle provide useful foundations.
- Generator, Flink streaming, idempotent projector, API/UI, lakehouse, analytics, observability, CI, and end-to-end reliability remain mostly unimplemented.
- Placeholder tests are not an executable quality gate.

Estimated phase completion:

| Area | Estimate |
|---|---:|
| Contracts and design | 75% |
| Core infrastructure | 55% |
| Synthetic generator | 55% |
| Flink online scoring | 25% |
| PostgreSQL projector | 35% |
| API/UI | 20% |
| Lakehouse/analytics | 5% |
| Tests, reliability, observability | 10% |

### Main implementation gaps

1. Kafka topic initialization is not installed or verified in the runtime image.
2. The Maven Flink POM lacks the required dependencies/plugins.
3. `FraudStreamingJob.java` only prints a startup message.
4. The generator, producer, projector, API repository, and Streamlit UI are placeholders.
5. PostgreSQL migrations exist, but migration execution and application wiring are not automated reliably.
6. dbt, Airflow, Trino, Iceberg, and LakeWriter are largely unavailable or incomplete.
7. The existing test suite does not currently validate the pipeline.
8. There is no real benchmark, chaos proof, dashboard, alert, or CI gate.

### Recommended definition of success

A successful MVP must run locally with one command and prove:

- 100 distinct synthetic transactions produce 100 durable decisions.
- Exact replay produces no duplicate decisions or cases.
- Hash conflicts are recorded and never overwrite originals.
- Invalid and late events are observable and counted.
- Analyst case updates are optimistic-concurrency safe and audited.
- Kafka offset commit occurs only after PostgreSQL commit.
- REST API serves data without direct UI database access.
- Unit, integration, and E2E tests pass automatically.

## 2. Execution sequence

Do not implement lakehouse or orchestration before the streaming path is reproducible. Build every vertical slice with an executable test.

## Phase 0 — Establish the working baseline

**Goal:** Convert the repository into a deterministic engineering workspace.

1. Fix `.gitignore`, `.env.example`, dependency declarations, and local environment instructions.
2. Add required code formatting and lint configuration for Python and Java.
3. Correct `Makefile` targets: `help`, `up-core`, `migrate`, `smoke`, `test`, `down`, and `clean`.
4. Ensure `docker compose config -q -f infra/compose.yml` succeeds.
5. Repair or replace `infra/kafka/init_topics.py` and install its runtime dependencies.
6. Add schema validation tooling to CI and local scripts.
7. Create a small valid fixture set and explicit invalid fixture set.

**Exit criteria:**

- `make up-core` starts Kafka, PostgreSQL, and Flink healthy.
- Topics are created once and remain unchanged on rerun.
- Both migrations execute from an empty database.
- No placeholder target silently reports success.

## Phase 1 — Contracts, canonicalization, and test oracle

**Goal:** Make every downstream service use one versioned contract.

1. Validate all JSON examples against Draft 2020-12 schemas.
2. Add canonical JSON generation and a reference implementation for transaction hashes.
3. Add canonical decision hash rules shared by Java and Python.
4. Write cross-language hash compatibility tests.
5. Upgrade `reference/score_oracle.py` tests for every action threshold and unknown signal.
6. Make transaction, decision, rejected, and label schema versions explicit.

**Exit criteria:**

- Java and Python canonicalize identical input identically.
- Hash mismatch scenarios are detected.
- Rules and schemas are immutable for existing versions.

## Phase 2 — Synthetic generator

**Goal:** Produce predictable raw data and independently available labels.

1. Implement typed settings and fail-fast configuration validation.
2. Implement deterministic UUID and timestamp generation from seed and start time.
3. Implement normal, high-amount, velocity, country-change, and new-device scenarios.
4. Add reproducible fault injection for malformed JSON and invalid fields.
5. Implement a Kafka producer with delivery acknowledgements and error reporting.
6. Implement CLI output counts for sent, accepted, failed, and injected-fault events.
7. Send labels on a separate topic so the online job cannot consume them.

**Exit criteria:**

- Same seed and start time create the same business payloads.
- 100 valid runs produce 100 raw and label messages.
- Delivery failures cause a non-zero process exit.

## Phase 3 — Minimal Flink vertical slice

**Goal:** Produce one scored decision per valid transaction.

1. Complete Maven dependencies, shade packaging, and an executable JAR.
2. Implement `RawRecord`, `Transaction`, `Features`, `Decision`, and `RejectedEvent` immutably.
3. Implement JSON parsing and contract validation outside the scoring state.
4. Add event-time extraction, bounded out-of-order watermarks, and partition idleness.
5. Implement `RuleSet` with policy validation and versioned thresholds.
6. Implement keyed account history and past-only feature calculation.
7. Implement exact duplicate detection and UUID/content conflict detection.
8. Implement side outputs for invalid and late events.
9. Implement scored, invalid, and late Kafka sinks.
10. Configure checkpoints and compatible state/operator UIDs.

**Exit criteria:**

- Unit tests cover validation, rule evaluation, duplicates, conflicts, late events, and feature windows.
- Local E2E processing yields expected decisions and rejection counts.
- Flink can restore from a checkpoint in a controlled restart test.

## Phase 4 — PostgreSQL and projector

**Goal:** Make serving state durable and replay-safe.

1. Integrate migrations through a migration runner rather than one-off manual SQL.
2. Implement typed projector settings and Kafka consumer configuration.
3. Validate decision JSON before opening a database transaction.
4. Verify transaction identity account and canonical input hash.
5. Insert transaction identity, decision, and review/flag case atomically.
6. Compare canonical decision hashes and persist conflicts instead of overwriting.
7. Commit PostgreSQL first, then commit Kafka offsets partition by partition.
8. Pause or alert on permanent schema or infrastructure errors instead of silently acknowledging records.

**Exit criteria:**

- Replay is idempotent for decisions and cases.
- Hash/account conflict does not overwrite original rows.
- Crash after PostgreSQL commit before offset commit is safely redelivered.

## Phase 5 — REST API and UI

**Goal:** Provide an authenticated analyst serving layer.

1. Implement typed settings and database repository interfaces.
2. Implement health/live and health/ready endpoints.
3. Implement paginated decisions and decisions-by-ID routes.
4. Implement cases and optimistic `PATCH /v1/cases/{id}` transitions.
5. Add OpenAPI request/response schemas and HTTP status mapping.
6. Add explicit demo authentication and role checks.
7. Add case audit and `409` version conflict behavior.
8. Implement Streamlit calls only through REST API.

**Exit criteria:**

- API tests cover success, auth, pagination, not-found, validation, and concurrency.
- Streamlit can display decisions and perform a versioned case update.
- UI has no PostgreSQL credentials or direct database access.

## Phase 6 — MVP end-to-end validation

**Goal:** Prove the complete hot path.

1. Add Docker Compose services for generator, projector, API, and UI after each service is buildable.
2. Add a single `make demo` or `make up-mvp` workflow.
3. Implement E2E fixture generation and expected-result assertions.
4. Validate 100 valid transactions, duplicates, conflicts, invalid events, and late events.
5. Assert transaction counts, decision counts, case counts, and Kafka lag are within expected ranges.

**Exit criteria:**

- A fresh machine can run the MVP from the README.
- E2E test passes without manual database or Kafka manipulation.
- A second developer can follow the README and reproduce the result.

## Phase 7 — Reliability and recovery

**Goal:** Validate crash semantics and make operations reproducible.

1. Document Flink, Kafka, PostgreSQL, projector, and application failure modes.
2. Implement controlled worker and database outage tests.
3. Measure recovery time and record expected/observed IDs.
4. Test checkpoint restore and Kafka replay from a captured offset range.
5. Define safe replay procedures with separate consumer groups and pipeline versions.
6. Add reconciliation checks for raw, classified, serving, and archive counts.

**Exit criteria:**

- No logical loss or silent duplicate during tested crashes.
- Replay and recovery actions are documented and automated where practical.

## Phase 8 — Lakehouse and independent archive

**Goal:** Add Iceberg as history, not as the decision-serving source of truth.

1. Start from a complete Compose analytics profile.
2. Provision MinIO buckets and an Iceberg REST catalogue.
3. Implement Bronze/Silver lakehouse DDL with source positions.
4. Implement `LakeWriterJob` as an independent replayable Flink job.
5. Configure Trino against the same Iceberg catalogue.
6. Add late, invalid, raw, label, and decision archive coverage.
7. Add independent reconciliation between Kafka, lake, and PostgreSQL.

**Exit criteria:**

- Trino can read records written by Flink.
- Lake writer restart does not block the hot path or alter serving decisions.

## Phase 9 — Analytics and orchestration

**Goal:** Convert the lakehouse into trusted batch metrics.

1. Complete dbt sources and freshness declarations.
2. Implement staging, canonicalization, fraud-hourly, rule-performance, and DQ marts.
3. Test duplicate elimination and conflict exclusion.
4. Add dbt model uniqueness, non-null, accepted-value, and freshness tests.
5. Implement hourly and reconciliation Airflow DAGs.
6. Re-run intervals and prove KPIs do not double-count.

**Exit criteria:**

- dbt parses and builds successfully.
- Synthetic fixtures produce known hourly and rule-performance totals.
- Reconciliation detects injected discrepancies and produces a report.

## Phase 10 — Observability, benchmarks, and CI

**Goal:** Turn the project into an evidence-producing platform.

1. Instrument generator, Flink, projector, API, DB, Kafka, and lake processes.
2. Export bounded metric names; never expose IDs or account values as labels.
3. Complete Prometheus scrape targets and AlertManager rules.
4. Import a Grafana dashboard with real metrics.
5. Build a deterministic benchmark using fixed hardware and versions.
6. Record throughput, lag, producer→PG p95/p99, errors, and recovery time.
7. Replace all placeholder tests with real CI gates.

**Exit criteria:**

- CI blocks schema drift, failed tests, formatting errors, and invalid builds.
- Benchmark reports measured values and explicitly marks unavailable values.
- No fake or unverifiable SLO is published.

## 3. Milestone order and suggested effort

| Milestone | Main result | Suggested effort |
|---|---|---:|
| 0. Baseline | Docker, migrations, Makefile, fixtures | 3–5 days |
| 1. Contracts | Canonical hashes and schemas | 2–3 days |
| 2. Generator | Deterministic Kafka production | 4–6 days |
| 3. Flink MVP | Validation, state, scoring, sinks | 7–10 days |
| 4. Projector | Idempotent PostgreSQL serving | 4–6 days |
| 5. API/UI | Analyst REST experience | 5–7 days |
| 6. MVP E2E | Fresh-machine demo | 3–5 days |
| 7. Recovery | Real crash/replay evidence | 3–5 days |
| 8. Lakehouse | Iceberg/Trino archive | 7–10 days |
| 9. Analytics | dbt/Airflow | 5–8 days |
| 10. Platform | Metrics, benchmark, CI | 5–7 days |

This is approximately 8–12 focused engineering weeks, depending on prior Kafka/Flink experience and available lab machines.

## 4. Branch plan

1. `feat/contracts-and-test-oracle`
2. `feat/core-infrastructure`
3. `feat/synthetic-generator`
4. `feat/flink-validation-score`
5. `feat/postgres-projector`
6. `feat/serving-api-ui`
7. `test/mvp-e2e-and-recovery`
8. `feat/iceberg-lakehouse`
9. `feat/dbt-airflow-analytics`
10. `feat/observability-benchmark-ci`

Every pull request should include tests and, where relevant, a runbook or ADR update.

## 5. Immediate next step

Start with **Phase 0 + Phase 1**. Do not start additional services or features until the core infrastructure, migration path, contract fixtures, and canonical hash implementation are independently verified.

The first implementation ticket should be:

- Repair `infra/kafka/init_topics.py` and its Compose dependencies.
- Implement and validate transaction fixtures.
- Add cross-language canonical hash tests.
- Make `make up-core`, `make migrate`, and `make smoke` truthful and executable.

**Overall project completion: 28%** across all 97 target files.

**MVP-critical completion: 42%** across infrastructure, contracts, generator, Flink foundations, projector, API/UI, and tests. This is the minimum current milestone rating; the 97-file full platform remains incomplete.

Evidence:
