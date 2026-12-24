# FraudStream — flux de données, frontières et interfaces exactes

## 1. Contextes et responsabilités

| Contexte | Source de vérité | Fichiers centraux | Frontière |
|---|---|---|---|
| Génération | dataset synthétique + run metadata | F23–F27 | Kafka raw/labels |
| Traitement | état Flink + offsets/checkpoints | F30–F42 | Kafka scored/invalid/late |
| Serving | PostgreSQL transaction_identity, decisions, cases | F16, F48–F51 | REST via F60 |
| Historique | Iceberg/MinIO (catalogue commun) | F72–F75 | Trino SQL |
| Analytics | vues canonisées/marts | F78–F84 | dbt/Airflow |
| Observabilité | métriques agrégées | F50, F89–F96 | Prometheus/Grafana |

## 2. Sequence nominale — un paiement fictif

```mermaid
sequenceDiagram
    participant Gen as F27 generator
    participant Kafka as Kafka raw
    participant Validate as F36 ValidateTransaction
    participant Score as F40 AccountScoreFunction
    participant Out as Kafka scored
    participant Project as F49 consumer
    participant PG as F48 PostgreSQL
    participant API as F59/F60 API
    participant UI as F63 Streamlit
    Gen->>Kafka: transaction bytes, key=account_id
    Kafka->>Validate: RawRecord(payload,topic,partition,offset)
    Validate->>Score: Transaction + event_time
    Score->>Score: dedup + features past observed + rule evaluator
    Score->>Out: Decision(transaction_id,versions,hashes,source)
    Out->>Project: consume
    Project->>PG: database transaction identity+decision+case
    PG-->>Project: COMMIT
    Project->>Out: commit offset
    UI->>API: GET /v1/decisions
    API->>PG: authorized query
    PG-->>API: page
    API-->>UI: response
```

## 3. Messages inter-services

| Message | Producer | Consumer | Key | Contrat |
|---|---|---|---|---|
| fraud.transactions.raw.v1 | F27 | F35/F36 + F75 | account_id | F05 après parsing ; accepte octets invalides |
| fraud.transactions.scored.v1 | F42 | F49 + F75 | transaction_id | F06 |
| fraud.transactions.invalid.v1 | F36/F40 | F75 + audit | topic/partition/offset | F07 kind INVALID/CONFLICT |
| fraud.transactions.late.v1 | F40 | F75 | transaction_id | F07 kind LATE |
| fraud.labels.v1 | F27 | F75/F82 | transaction_id | F08 |
| fraud.cases.events.v1 | F97 option | consumer aval | case_id | event_id stable/outbox |

F06 contient les deux hashes. Canonical input hash = SHA-256 de représentation JSON canonique des champs métier de transaction, hors produced_at (timestamp de transport). Canonical decision hash = SHA-256 de représentation canonique de la décision métier hors source/produced_at/scored_at/canonical_decision_hash. Conserver le même encodage UTF-8, clés triées et types numériques dans Java et Python ; test cross-language avant release. Le projector vérifie l'identité du compte et les hashes avant écriture. La décision inclut channel pour les KPIs.

## 4. State Flink et règles

```text
RawRecord
  ├─ parsing échoue → RejectedEvent (coordinate source)
  └─ Transaction
      ├─ event_time et watermark initiale (10 s retard / idleness 30 s)
      └─ keyBy(account_id)
          ├─ même transaction ID et hash → duplicate metric, pas décision
          ├─ même ID, autre hash → conflict DLQ
          ├─ event_time <= current_watermark → late side output
          └─ features des observations antérieures dans l'historique
              → score versionné
              → état mis à jour
              → Decision
```

Les valeurs de scoring sont exclusivement de démonstration, sans validité financière réelle. Les labels n'entrent jamais dans le job de score. L'état récent est indexé par temps métier, conçu pour éviter le look-ahead, et nettoyé selon fenêtre et watermark. Le registre dedup a TTL ; au-delà, les contraintes PG et la canonisation analytique restent nécessaires. Un score online est provisoire vis-à-vis des événements non reçus.

## 5. Table mapping et idempotence

| Table | Grain | Clé | Writer |
|---|---|---|---|
| transaction_identity | transaction globale | transaction_id | F48 |
| decisions | decision par versions | decision_id ; unique tx/rules/pipeline | F48 |
| cases | cas analytique d'une décision REVIEW/FLAG | case_id, unique decision_id | F48/F58 |
| case_audit | transition | audit_id | F58 |
| projection_conflicts | incident source | position + reason_code | F48 |
| bronze.raw_messages | message physique | topic/partition/offset logique | F75 |
| silver.scored_observations | événement livré | decision_id + observation | F75 |
| silver.decisions_canonical | décision canonique | decision_id | F80 |
| gold.fraud_hourly | heure × channel × version | grain analytique | F81 |
| gold.rule_performance | jour × version | grain analytique | F82 |

PostgreSQL contraintes DDL assurent l'unicité persistante, pas Kafka/PG/Iceberg atomiquement. Le job Iceberg est indépendant et réconcilié via F87. Les observations dupliquées dans le lake ne sont pas masquées : F80 les canonise et F83 les mesure.

## 6. REST API et erreurs

| Méthode | Route | Entrée | Sortie | Codes |
|---|---|---|---|---|
| GET | /health/live | rien | status | 200 |
| GET | /health/ready | rien | status DB | 200, 503 |
| GET | /v1/decisions | filters + cursor | page DecisionView | 200, 401, 403, 422 |
| GET | /v1/decisions/{id} | decision_id | DecisionView | 200, 404 |
| GET | /v1/cases | status/cursor | page CaseView | 200, 401, 403 |
| PATCH | /v1/cases/{id} | new status + expected_version | CaseView | 200, 409, 422, 404 |
| GET | /v1/kpis | window | counts, rates | 200, 422 |
| GET | /metrics | réseau interne | métriques | 200 |

F57 impose les rôles ; F58 effectue une transaction case status/version/audit. Les IDs décision, compte et transaction ne deviennent jamais des labels Prometheus.

## 7. Reprise après panne

- Crash Flink : restaurer le dernier checkpoint compatible, offsets et état. Tester F94.
- Crash projector après commit DB avant commit Kafka : Kafka redélivre, F48 reconnaît décision existante. Hash métier divergent → incident, jamais écrasement silencieux.
- Base indisponible : pause/backoff. Ne pas acquitter les offsets sans traitement durable.
- Mode transactional Kafka : utiliser sink exactly-once + checkpoints + préfixe transactionnel unique, lecteurs read_committed. La visibilité dépend du checkpoint. Benchmarker indépendamment ; ne pas annoncer un exactly-once global.
- Replay offline : séparer consumer group/pipeline_version ; ne pas modifier l'ancienne décision sans audit.
