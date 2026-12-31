# FraudStream

FraudStream simulates how a payment risk team detects and investigates suspicious card transactions in real time. It generates synthetic payments in Moroccan dirhams (MAD), explains each risk decision, and opens a case when a payment warrants review. It also measures how well the rules performed once the synthetic outcomes become available.

## What happens to a payment

Suppose a card makes several purchases in quick succession and then appears in a new country on an unfamiliar device. FraudStream looks back at the account's previous five event-time minutes. In the demo rules, the recent activity, country change and unfamiliar device add up to **65/100**, so the payment goes to **REVIEW**. The analyst sees the score and the reasons behind it.

| Decision | Score | What happens |
| --- | --- | --- |
| **ALLOW** | 0–39 | Record the decision without opening a case. |
| **REVIEW** | 40–74 | Open a case for analyst review. |
| **FLAG** | 75–100 | Open a case for a high-risk payment. |

An analyst can inspect a decision, move its case into review, and resolve or dismiss it. The audit trail records each change. If another analyst updates the same case first, the API returns a conflict so the second update cannot overwrite it.

## What you can explore

- **Fraud and legitimate behavior.** The generator includes account takeover, rapid spending, card testing, high-amount fraud, legitimate travel and legitimate large purchases. Each run can be repeated with the same seed and start time.
- **Payment search and review.** Find records by account, transaction or case ID prefix. The review queue shows risk and decision details and puts higher-risk cases first.
- **Duplicate and late payments.** Replaying a payment does not create a second durable decision or case. Malformed events, conflicting records and payments behind the event-time watermark are recorded separately. Decisions reflect the history available when the event is scored.
- **Rule performance.** The **Rule evaluation** view shows precision, recall, and false positives and negatives by scenario and rule version. It uses labels that are available by the chosen cutoff. Review and flag decisions both count as alerts.
- **Reconciliation.** Follow archived payment records to their score, rejection or replay outcome. The report highlights unresolved inputs and decisions that reached the archive before the serving database. It also reports measured score-to-database latency.
- **Historical analysis.** The History view shows payment decisions by event hour. An independent service publishes versioned Parquet snapshots of decisions and Kafka evidence, with an atomic pointer to the latest complete snapshot. DuckDB runs the historical queries.

## Try the demo

Run these commands from the project root with Docker Compose.

```sh
docker compose -f infra/compose.yml up -d --build
docker compose -f infra/compose.yml run --rm generator --count 35 --seed 42
```

Open the [analyst workspace](http://localhost:8501) to see current payment activity and priority cases. In **Tools**, simulate a payment to inspect scoring rules or trace a transaction through its decisions, cases, and archived receipts. **Account** saves the demo analyst's name, time zone, and starting page. The [API docs](http://localhost:8000/docs) use the demo bearer token `fraudstream-local-demo`. Set `API_DEMO_TOKEN` in a root `.env` file to change it.

Run the same generator command to replay the original payments. For a fresh sequence, choose a different seed and a later `--start-time`. Use `--scenario-set legacy` to replay a run created with the original generator.

## Verify the behavior

```sh
python -m pip install pytest httpx "kafka-python>=2.2.15,<3" ./services/api ./services/generator ./services/projector
python -m pytest -q
mvn -B -f flink-jobs/pom.xml package
```

With the demo running, `python -m pytest -q tests/e2e --run-live` verifies the Kafka-to-database pipeline, duplicate replay, rejection routing, and evidence capture. CI also restarts the Flink worker after a checkpoint and checks that the next payment sees the restored account history. See the [runbook](docs/runbook.md) for verification details.

Run `python -m benchmarks.capacity --count 500` against the running demo to measure delivery throughput and publish-to-database latency. See the [runbook](docs/runbook.md) for database roles, snapshot retention, and deployment boundaries.

FraudStream uses synthetic data and loopback-only host ports. Separate database roles and unprivileged application containers limit what each service can access.
