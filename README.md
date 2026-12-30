# FraudStream

FraudStream is a real-time fraud detection and analyst review demo for synthetic card payments in Moroccan dirhams. It simulates payment events, scores them with explainable rules, stores the decisions and their audit trail, and surfaces flagged transactions in an analyst console.

## Run the demo

From the project root, with Docker and Docker Compose installed:

```sh
docker compose -f infra/compose.yml up -d --build
docker compose -f infra/compose.yml run --rm generator --count 100 --seed 42
```

- **Analyst console** at [localhost:8501](http://localhost:8501) for decisions and case updates.
- **API docs** at [localhost:8000/docs](http://localhost:8000/docs). Use the bearer token `fraudstream-local-demo` or set `API_DEMO_TOKEN` in a root `.env` file.
- **Flink dashboard** at [localhost:8081](http://localhost:8081) for job state and checkpoints.

The same seed and start time replay the same transaction IDs. Use a different seed and a later `--start-time` to generate fresh payments after an existing run. You can also inject duplicate, malformed, and out-of-order events with `--duplicate-rate`, `--malformed-rate`, and `--late-rate`.

```sh
docker compose -f infra/compose.yml down
```

## How it works

```text
Synthetic generator  →  Kafka raw payments  →  Flink validation and rules
                                                ├─→ Kafka invalid and conflicting events
                                                ├─→ Kafka late events
                                                └─→ Kafka decisions  →  Projector  →  PostgreSQL
                                                                                          ↓
                                                                                  FastAPI  →  Streamlit
```

- **Scoring.** Flink evaluates synthetic payment amounts, account velocity, device changes and country changes over the preceding five event-time minutes. It emits `ALLOW`, `REVIEW`, or `FLAG` with the signals that fired. Scores are provisional when events arrive out of order.
- **Replay.** Flink checks account-scoped transaction IDs and input hashes. The PostgreSQL projector checks durable identity and decision hashes, then commits the Kafka offset after the database transaction. Review and flag decisions create one case per decision.
- **Case review.** Analysts can move an open case into review or dismiss it, then resolve or dismiss an in-review case. Case updates check the version and record the change in the audit table.
- **Data contracts.** [JSON Schemas](contracts/) define transactions, decisions, rejections and the separate synthetic truth labels. Scoring consumes the transaction topic.

## Test and operate

For local development with Python 3.11+, Java 17 and Maven:

```sh
python -m pip install pytest httpx ./services/api ./services/generator ./services/projector
python -m pytest -q
mvn -B -f flink-jobs/pom.xml test
```

With the Docker stack running, use `python -m pytest -q tests/e2e --run-live` for the transaction replay and rejection test. The [runbook](docs/runbook.md) covers service checks and database initialization.

FraudStream uses synthetic data, a single local broker, and demo authentication. The next milestones are checkpoint recovery drills, measured throughput and latency, and a lakehouse for historical rule evaluation.
