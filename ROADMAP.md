# FraudStream — Roadmap A→Z (Expert Data Eng / SWE)

## 0. Principes
- Vertical slices, not big-bang. Chaque jalon = test automatique + runbook.
- At-least-once + projection idempotente. Pas de transaction distribuée.
- Données 100% synthétiques. Aucun SLA revendiqué avant mesure.

## 1. Phases (BUILD_ORDER)
1. M0 Fondations: contrats JSON, rules-v1, DDL, ADR, config.
2. M1 Infra: compose (Kafka KRaft, PG, Flink), topics idempotents, migrations.
3. M2 Ingestion: generator seedé + faults + labels indépendants.
4. M3 Streaming: validation, event-time, state, scoring, sinks.
5. M4 Serving: projector idempotent PG + offset commit après DB.
6. M5 Restitution: API + UI + auth démo.
7. M6 Fiabilité: replay, crash tests, runbook.
8. M7 Lakehouse: MinIO, Iceberg, lake writer, Trino.
9. M8 Analytics: dbt, Airflow, réconciliation.
10. M9 Exploitation: metrics, alerts, CI, benchmark, mode transactional.

## 2. Ordre de code (premier)
F05→F06→F07→F08 (contrats) → F13 (compose) → F27 (generator) → F36,F39 (validation+rules) → F40 (stateful) → F48 (projector) → F60 (API) → F69 (E2E vert).

## 3. Branches
feat/contracts-and-infra → feat/synthetic-generator → feat/flink-validation-score → feat/postgres-projector → feat/serving-api-ui → test/recovery-and-replay → feat/iceberg-analytics → feat/observability-benchmark.

## 4. Critères de done MVP
- 100 tx valides distinctes → 100 décisions après stabilisation.
- Doublon exact → 1 décision durable.
- Conflit UUID/contenu → incident, original inchangé.
- Intervention analyste versionnée + auditée.
- API/UI sans accès DB direct.
- Latence producteur→commit PG mesurée (pas de SLA).

## 5. Tests obligatoires
- Unit: RuleSet, AccountHistory, ValidateTransaction.
- Integration: projector replay, API pagination/concurrency.
- E2E: pipeline complet.
- Chaos: worker/DB crash + reprise.
- Load: benchmark débit/latence.

## 6. Risques & mitigations
- State Flink non-borné → TTL 24h + eviction 5min + cap par compte.
- Double projection → contrainte unique + hash compare + never overwrite.
- Late events → watermark 10s + side output late.
- Schema drift → version immuable v1 + migration outbox optionnel.

## 7. Definition of done globale
Tous les fichiers F01–F97 implémentés selon file-specs/, tests verts, CI vert, runbook validé par un second dev.
