# FraudStream — Architecture fichier par fichier

**Dossier de conception technique • 97 fichiers cibles • 10 fichiers cibles fournis dans starter/**

Ce document répond à la question : **quel fichier créer, dans quel répertoire, avec quelle responsabilité, quelles interfaces et quels tests ?** Il complète le dossier d'architecture logique initial et constitue une spécification pour développer le dépôt GitHub.

## Statuts et usage

- **starter fourni** : un fichier source/configuration/contrat initial est réellement présent sous starter/. Il doit être intégré et testé dans le dépôt réel.
- **à implémenter** : fichier cible précisément spécifié, mais pas encore codé. La fiche miroir sous file-specs/ décrit son contenu attendu.
- Les signatures sont des contrats de conception, à ajuster à la version exacte des bibliothèques choisies.
- Les liens entre fichiers désignent des dépendances de conception, pas nécessairement des imports directs ni un ordre topologique strict.
- Consulter CRITICAL_MODULES.md pour les algorithmes, pseudocode et frontières des modules critiques.
- Suivre BUILD_ORDER.md pour construire une première tranche verticale fonctionnelle, puis compléter les extensions. DATA_FLOW_AND_INTERFACES.md contient les flux et les frontières de responsabilité.
- Les cibles de performance sont à mesurer sur la machine. Aucun benchmark distribué n'a été exécuté.

## Arborescence du dépôt cible

```text
01-FraudStream/
├── .github/
│   └── workflows/
│       └── ci.yml
├── analytics/
│   └── dbt/
│       ├── models/
│       │   ├── intermediate/
│       │   │   └── int_decisions_canonical.sql
│       │   ├── marts/
│       │   │   ├── data_quality_daily.sql
│       │   │   ├── fraud_hourly.sql
│       │   │   └── rule_performance.sql
│       │   ├── staging/
│       │   │   └── stg_decisions.sql
│       │   ├── schema.yml
│       │   └── sources.yml
│       ├── dbt_project.yml
│       └── profiles.yml.example
├── config/
│   ├── rules-v1.json
│   └── topics.yaml
├── contracts/
│   ├── decision.schema.json
│   ├── label.schema.json
│   ├── rejected-event.schema.json
│   └── transaction.schema.json
├── db/
│   └── migrations/
│       ├── 001_serving.sql
│       └── 002_case_outbox.sql
├── docs/
│   ├── adr/
│   │   └── 0001-streaming-and-consistency.md
│   ├── architecture.md
│   ├── benchmark.md
│   └── runbook.md
├── flink-jobs/
│   ├── src/
│   │   ├── main/
│   │   │   └── java/
│   │   │       └── com/
│   │   │           └── fraudstream/
│   │   │               ├── config/
│   │   │               │   └── JobConfig.java
│   │   │               ├── lake/
│   │   │               │   └── LakeWriterJob.java
│   │   │               ├── model/
│   │   │               │   ├── Decision.java
│   │   │               │   ├── Features.java
│   │   │               │   ├── RawRecord.java
│   │   │               │   ├── RejectedEvent.java
│   │   │               │   └── Transaction.java
│   │   │               ├── operator/
│   │   │               │   ├── AccountScoreFunction.java
│   │   │               │   └── ValidateTransaction.java
│   │   │               ├── rules/
│   │   │               │   └── RuleSet.java
│   │   │               ├── sink/
│   │   │               │   └── KafkaSinks.java
│   │   │               ├── source/
│   │   │               │   └── RawKafkaDeserializer.java
│   │   │               ├── state/
│   │   │               │   └── AccountHistory.java
│   │   │               ├── time/
│   │   │               │   └── EventTimePolicy.java
│   │   │               └── FraudStreamingJob.java
│   │   └── test/
│   │       └── java/
│   │           └── com/
│   │               └── fraudstream/
│   │                   ├── AccountScoreFunctionTest.java
│   │                   └── RuleSetTest.java
│   └── pom.xml
├── infra/
│   ├── flink/
│   │   ├── flink-conf.yaml
│   │   └── submit_job.sh
│   ├── grafana/
│   │   └── dashboards/
│   │       └── fraudstream.json
│   ├── iceberg/
│   │   └── catalog.yaml
│   ├── kafka/
│   │   └── init_topics.py
│   ├── minio/
│   │   └── init_buckets.sh
│   ├── prometheus/
│   │   ├── alerts.yml
│   │   └── prometheus.yml
│   ├── trino/
│   │   └── catalog/
│   │       └── iceberg.properties
│   ├── compose.analytics.yml
│   ├── compose.observability.yml
│   └── compose.yml
├── lakehouse/
│   └── ddl/
│       └── 001_tables.sql
├── orchestration/
│   ├── dags/
│   │   ├── daily_reconciliation.py
│   │   ├── hourly_gold.py
│   │   └── iceberg_maintenance.py
│   └── requirements.txt
├── services/
│   ├── api/
│   │   ├── src/
│   │   │   └── fraud_api/
│   │   │       ├── __init__.py
│   │   │       ├── main.py
│   │   │       ├── repository.py
│   │   │       ├── routes.py
│   │   │       ├── schemas.py
│   │   │       ├── security.py
│   │   │       └── settings.py
│   │   ├── Dockerfile
│   │   └── pyproject.toml
│   ├── generator/
│   │   ├── src/
│   │   │   └── fraudgen/
│   │   │       ├── __init__.py
│   │   │       ├── faults.py
│   │   │       ├── main.py
│   │   │       ├── models.py
│   │   │       ├── producer.py
│   │   │       ├── scenarios.py
│   │   │       └── settings.py
│   │   ├── Dockerfile
│   │   └── pyproject.toml
│   ├── projector/
│   │   ├── src/
│   │   │   └── fraudprojector/
│   │   │       ├── __init__.py
│   │   │       ├── consumer.py
│   │   │       ├── main.py
│   │   │       ├── metrics.py
│   │   │       ├── outbox_publisher.py
│   │   │       ├── repository.py
│   │   │       └── settings.py
│   │   ├── Dockerfile
│   │   └── pyproject.toml
│   └── ui/
│       ├── app.py
│       ├── Dockerfile
│       └── pyproject.toml
├── tests/
│   ├── chaos/
│   │   └── test_recovery.py
│   ├── e2e/
│   │   └── test_pipeline.py
│   ├── fixtures/
│   │   └── transactions.jsonl
│   ├── integration/
│   │   ├── test_api.py
│   │   └── test_projector.py
│   └── load/
│       └── benchmark.py
├── .env.example
├── .gitignore
├── Makefile
└── README.md
```

## Répartition des fichiers

| Phase | Domaine | Nombre | Starter fourni |
|---|---|---:|---:|
| 01 | Contrats et décisions | 12 | 8 |
| 02 | Infrastructure et base serving | 6 | 2 |
| 03 | Production synthétique | 9 | 0 |
| 04 | Streaming Flink | 16 | 0 |
| 05 | Projection idempotente | 8 | 0 |
| 06 | API et interface | 12 | 0 |
| 07 | Tests MVP | 6 | 0 |
| 08 | Lakehouse | 6 | 0 |
| 09 | Analytics & orchestration | 13 | 0 |
| 10 | Observabilité, CI & benchmark | 9 | 0 |

## Catalogue exhaustif

---

## Phase 01 — Contrats et décisions

### F01 — `README.md`

**État :** à implémenter.

- **Rôle :** Point d’entrée du dépôt et parcours de reproduction.
- **Interface / données :** Prérequis JDK/Python/Docker compatibles, liens docs, commandes make et données synthétiques.
- **Logique :** Présenter le chemin minimal puis les profils analytics et observability ; distinguer objectifs SLO des mesures réelles.
- **Fichiers liés :** F02 (`docs/architecture.md`), F03 (`docs/adr/0001-streaming-and-consistency.md`), F04 (`docs/runbook.md`)
- **Acceptance :** Un nouveau développeur sait démarrer le MVP et reproduire la démo sans lire le code.
- **Fiche individuelle :** [F01](file-specs/README.md.md)


### F02 — `docs/architecture.md`

**État :** à implémenter.

- **Rôle :** Architecture logique, physique et frontières de responsabilité.
- **Interface / données :** C4 context/container, topic map, flux hot path et batch, modèle des données.
- **Logique :** Préciser les unités MAD en centimes, PostgreSQL comme serving, Kafka comme journal temporaire, Iceberg comme archive analytique ; pas de transaction distribuée.
- **Fichiers liés :** F05 (`contracts/transaction.schema.json`), F06 (`contracts/decision.schema.json`), F07 (`contracts/rejected-event.schema.json`)
- **Acceptance :** Le schéma identifie chaque service, topic, base et sens des flux.
- **Fiche individuelle :** [F02](file-specs/docs/architecture.md.md)


### F03 — `docs/adr/0001-streaming-and-consistency.md`

**État :** à implémenter.

- **Rôle :** Registre des décisions techniques.
- **Interface / données :** Choix Flink vs Spark, Iceberg vs Delta, delivery at-least-once vs transactionnel, Redis optionnel.
- **Logique :** Consigner contexte, options, conséquences et conditions de révision ; latence de visibilité dépend des checkpoints transactionnels.
- **Fichiers liés :** F02 (`docs/architecture.md`)
- **Acceptance :** Les garanties sont correctement limitées à chaque frontière.
- **Fiche individuelle :** [F03](file-specs/docs/adr/0001-streaming-and-consistency.md.md)


### F04 — `docs/runbook.md`

**État :** à implémenter.

- **Rôle :** Procédure de récupération et incidents de démonstration.
- **Interface / données :** Lag, panne PG, perte worker, conflits, late events, corruption de checkpoint.
- **Logique :** Documenter diagnostic → isolation → reprise → réconciliation ; le reset d’offset est un run séparé, jamais une correction improvisée.
- **Fichiers liés :** F02 (`docs/architecture.md`)
- **Acceptance :** Un autre développeur peut suivre une panne et produire un rapport.
- **Fiche individuelle :** [F04](file-specs/docs/runbook.md.md)


### F05 — `contracts/transaction.schema.json`

**État :** starter fourni.

- **Rôle :** Contrat canonique d’une transaction valide.
- **Interface / données :** JSON Schema Draft 2020-12: UUID, account_id, event_time UTC, produced_at, amount_minor, MAD, country, device.
- **Logique :** Valider type et format avant timestamp Flink ; refuser champs absents et montant <=0 ; version v1 immuable.
- **Fichiers liés :** Aucune.
- **Acceptance :** Les fixtures valides passent, les cas invalides échouent.
- **Fiche individuelle :** [F05](file-specs/contracts/transaction.schema.json.md)


### F06 — `contracts/decision.schema.json`

**État :** starter fourni.

- **Rôle :** Contrat du message de décision calculé.
- **Interface / données :** decision_id, transaction_id, rule/pipeline_version, risk_score, reasons, features, channel, canonical_input_hash, canonical_decision_hash, source offset, timestamps.
- **Logique :** ID stable à partir transactionId + versions ; distinguer champs métier et horodatages techniques ; score entre 0 et 100.
- **Fichiers liés :** F05 (`contracts/transaction.schema.json`)
- **Acceptance :** Une décision conforme peut être ingérée par projector ; conflit de contenu détectable.
- **Fiche individuelle :** [F06](file-specs/contracts/decision.schema.json.md)


### F07 — `contracts/rejected-event.schema.json`

**État :** starter fourni.

- **Rôle :** Contrat commun DLQ et late topic.
- **Interface / données :** source_topic, partition, offset, error_code, reason, observed_at, payload_ref ou bytes protégés.
- **Logique :** Éviter les données sensibles dans les logs ; inclure watermark si late et trace du schéma ; pas de drop silencieux.
- **Fichiers liés :** F05 (`contracts/transaction.schema.json`)
- **Acceptance :** Un rejet est traçable jusqu’à la source et rejouable selon runbook.
- **Fiche individuelle :** [F07](file-specs/contracts/rejected-event.schema.json.md)


### F08 — `contracts/label.schema.json`

**État :** starter fourni.

- **Rôle :** Contrat indépendant de vérité terrain synthétique.
- **Interface / données :** transaction_id, is_fraud, scenario, label_available_at.
- **Logique :** Aucune feature du scoring ne dépend du label ; utiliser labels seulement en évaluation as-of.
- **Fichiers liés :** F05 (`contracts/transaction.schema.json`)
- **Acceptance :** Impossible de joindre le label au flux online par configuration du job.
- **Fiche individuelle :** [F08](file-specs/contracts/label.schema.json.md)


### F09 — `config/topics.yaml`

**État :** starter fourni.

- **Rôle :** Dictionnaire exécutable des topics et paramètres.
- **Interface / données :** raw/scored/invalid/late/labels v1 et case events optionnel, key, partitions, RF local, retention_ms.
- **Logique :** Initialiser de manière idempotente ; raw accepte octets, autres topics contractuels ; 3 partitions locales.
- **Fichiers liés :** F05 (`contracts/transaction.schema.json`), F06 (`contracts/decision.schema.json`), F07 (`contracts/rejected-event.schema.json`), F08 (`contracts/label.schema.json`)
- **Acceptance :** Deux exécutions de l’init ne recréent ni ne suppriment des topics.
- **Fiche individuelle :** [F09](file-specs/config/topics.yaml.md)


### F10 — `config/rules-v1.json`

**État :** starter fourni.

- **Rôle :** Politique de scoring de démonstration versionnée.
- **Interface / données :** Poids de signaux synthétiques, seuils ALLOW/REVIEW/FLAG, version, fenêtre et unités.
- **Logique :** Somme bornée à 100 ; aucun vrai seuil bancaire ; validation de config et version incluse dans chaque décision.
- **Fichiers liés :** F06 (`contracts/decision.schema.json`)
- **Acceptance :** Un changement de politique nécessite nouvelle version et tests de fixtures.
- **Fiche individuelle :** [F10](file-specs/config/rules-v1.json.md)


### F11 — `.env.example`

**État :** starter fourni.

- **Rôle :** Contrat de configuration locale sans secret réel.
- **Interface / données :** Kafka endpoints, DSN, S3 endpoint, Flink checkpoint URI, topic names, log level.
- **Logique :** Proposer des placeholders ; distinguer host docker et host machine ; aucun token commité.
- **Fichiers liés :** F09 (`config/topics.yaml`)
- **Acceptance :** Les noms des variables correspondent aux consommateurs ; .env ignoré.
- **Fiche individuelle :** [F11](file-specs/.env.example.md)


### F12 — `.gitignore`

**État :** starter fourni.

- **Rôle :** Hygiène Git.
- **Interface / données :** .env, build outputs, virtualenv, checkpoint, données synthétiques volumineuses, secrets, logs.
- **Logique :** Autoriser .env.example et petites fixtures versionnées.
- **Fichiers liés :** Aucune.
- **Acceptance :** Aucun secret ou binaire généré dans git status.
- **Fiche individuelle :** [F12](file-specs/.gitignore.md)


---

## Phase 02 — Infrastructure et base serving

### F13 — `infra/compose.yml`

**État :** à implémenter.

- **Rôle :** Infrastructure core locale.
- **Interface / données :** Services Kafka KRaft, kafka-init, PostgreSQL, jobmanager, taskmanager, job-submit, generator, projector, API, UI.
- **Logique :** Healthchecks, dépendances migrations/init, volumes durables et localhost pour ports exposés ; images pin après validation de compatibilité.
- **Fichiers liés :** F09 (`config/topics.yaml`), F11 (`.env.example`)
- **Acceptance :** docker compose config valide ; core healthy ; persistance après restart.
- **Fiche individuelle :** [F13](file-specs/infra/compose.yml.md)


### F14 — `infra/kafka/init_topics.py`

**État :** à implémenter.

- **Rôle :** Provisionnement idempotent du broker.
- **Interface / données :** Lire topics.yaml via admin client ; create_topics, describe_topics.
- **Logique :** Créer uniquement si absent ; sur divergence de partitions/retention, signaler et ne pas effacer.
- **Fichiers liés :** F09 (`config/topics.yaml`), F13 (`infra/compose.yml`)
- **Acceptance :** Relance sans mutation destructive ; vérification de configuration.
- **Fiche individuelle :** [F14](file-specs/infra/kafka/init_topics.py.md)


### F15 — `infra/flink/flink-conf.yaml`

**État :** à implémenter.

- **Rôle :** Paramètres communs JobManager/TaskManager.
- **Interface / données :** Slots, mémoire, restart policy, checkpoint interval, URI durable, metrics reporter.
- **Logique :** Valeurs initiales local et variables substituées ; IDs opérateurs stables côté job ; init du stockage avant démarrage.
- **Fichiers liés :** F11 (`.env.example`), F13 (`infra/compose.yml`)
- **Acceptance :** Checkpoint terminé puis restart depuis checkpoint testé.
- **Fiche individuelle :** [F15](file-specs/infra/flink/flink-conf.yaml.md)


### F16 — `db/migrations/001_serving.sql`

**État :** starter fourni.

- **Rôle :** Schéma de serving source de vérité métier des cas.
- **Interface / données :** transaction_identity, decisions, cases, case_audit, projection_conflicts, indexes.
- **Logique :** Contraintes uniques et FK ; politique v1 sur action/score ; décision immuable ; commits atomiques.
- **Fichiers liés :** F06 (`contracts/decision.schema.json`), F10 (`config/rules-v1.json`)
- **Acceptance :** Migration vide réussit ; doublon refusé ; état cas versionné.
- **Fiche individuelle :** [F16](file-specs/db/migrations/001_serving.sql.md)


### F17 — `db/migrations/002_case_outbox.sql`

**État :** starter fourni.

- **Rôle :** Extension publication asynchrone transitions analystes.
- **Interface / données :** outbox_id, case_id, event_type, payload, occurred_at, published_at.
- **Logique :** Insérer dans transaction de changement de cas ; publisher retry par ID, compensation si échec.
- **Fichiers liés :** F16 (`db/migrations/001_serving.sql`)
- **Acceptance :** Crash après commit ne perd pas l’événement ; publication en doublon neutralisée.
- **Fiche individuelle :** [F17](file-specs/db/migrations/002_case_outbox.sql.md)


### F18 — `Makefile`

**État :** à implémenter.

- **Rôle :** Interface CLI développeur.
- **Interface / données :** up-core, migrate, seed, deploy-flink, smoke, unit, integration, benchmark, down.
- **Logique :** Commandes reproductibles sans effacer les volumes par défaut ; profile analytics séparé.
- **Fichiers liés :** F13 (`infra/compose.yml`), F14 (`infra/kafka/init_topics.py`), F16 (`db/migrations/001_serving.sql`)
- **Acceptance :** make help liste les cibles ; smoke échoue si dépendance indisponible.
- **Fiche individuelle :** [F18](file-specs/Makefile.md)


---

## Phase 03 — Production synthétique

### F19 — `services/generator/pyproject.toml`

**État :** à implémenter.

- **Rôle :** Packaging et dépendances du producteur.
- **Interface / données :** Python, confluent-kafka, Faker, jsonschema, CLI fraudgen.
- **Logique :** Versions verrouillées après test ; entrypoint vers fraudgen.main:main.
- **Fichiers liés :** F05 (`contracts/transaction.schema.json`)
- **Acceptance :** Installation propre et commande --help.
- **Fiche individuelle :** [F19](file-specs/services/generator/pyproject.toml.md)


### F20 — `services/generator/Dockerfile`

**État :** à implémenter.

- **Rôle :** Image reproductible du générateur.
- **Interface / données :** Base Python pin, install projet, copie contracts/config, compte non-root.
- **Logique :** Pas de secrets au build ; entrypoint CLI et signal shutdown propre.
- **Fichiers liés :** F19 (`services/generator/pyproject.toml`), F11 (`.env.example`)
- **Acceptance :** Image démarre et lit configuration injectée.
- **Fiche individuelle :** [F20](file-specs/services/generator/Dockerfile.md)


### F21 — `services/generator/src/fraudgen/__init__.py`

**État :** à implémenter.

- **Rôle :** Racine du package Python.
- **Interface / données :** Version de package et namespace.
- **Logique :** Aucun effet I/O à import.
- **Fichiers liés :** F19 (`services/generator/pyproject.toml`)
- **Acceptance :** Import fonctionne sans Kafka.
- **Fiche individuelle :** [F21](file-specs/services/generator/src/fraudgen/__init__.py.md)


### F22 — `services/generator/src/fraudgen/settings.py`

**État :** à implémenter.

- **Rôle :** Configuration typée du simulateur.
- **Interface / données :** GeneratorSettings.from_env(): seed, rate, count, brokers, topics, scénario.
- **Logique :** Valider rate>0 et count positif ; ne jamais imprimer DSN/secrets.
- **Fichiers liés :** F11 (`.env.example`), F09 (`config/topics.yaml`)
- **Acceptance :** Variables invalides échouent avant production.
- **Fiche individuelle :** [F22](file-specs/services/generator/src/fraudgen/settings.py.md)


### F23 — `services/generator/src/fraudgen/models.py`

**État :** à implémenter.

- **Rôle :** Modèle transaction synthétique et sérialisation.
- **Interface / données :** Transaction dataclass, to_payload(); label séparé.
- **Logique :** Montants entiers, UTC ISO, UUID stables à partir du seed lorsque déterminisme demandé.
- **Fichiers liés :** F05 (`contracts/transaction.schema.json`), F08 (`contracts/label.schema.json`)
- **Acceptance :** Fixture JSON conforme au contrat ; aucun label dans transaction.
- **Fiche individuelle :** [F23](file-specs/services/generator/src/fraudgen/models.py.md)


### F24 — `services/generator/src/fraudgen/scenarios.py`

**État :** à implémenter.

- **Rôle :** Génération de transactions normales et scénarios étiquetés.
- **Interface / données :** generate(seed, count, start_time) → Iterator[ScenarioRecord(transaction,label)].
- **Logique :** Distribuer comptes, commerçants et canaux fictifs ; labels indépendants, exemples difficiles ; enregistrer seed.
- **Fichiers liés :** F23 (`services/generator/src/fraudgen/models.py`), F08 (`contracts/label.schema.json`)
- **Acceptance :** Deux runs même seed et start_time produisent mêmes événements métier.
- **Fiche individuelle :** [F24](file-specs/services/generator/src/fraudgen/scenarios.py.md)


### F25 — `services/generator/src/fraudgen/faults.py`

**État :** à implémenter.

- **Rôle :** Injection contrôlée de défauts de données.
- **Interface / données :** inject(records, duplicate_rate, malformed_rate, late_rate) → Iterator[RawMessage].
- **Logique :** Dupliquer UUID exact, modifier payload pour conflit, créer octets non JSON, décaler event_time ; marquer type dans journal de test séparé.
- **Fichiers liés :** F24 (`services/generator/src/fraudgen/scenarios.py`), F07 (`contracts/rejected-event.schema.json`)
- **Acceptance :** Le nombre de défauts injectés est mesurable et reproductible.
- **Fiche individuelle :** [F25](file-specs/services/generator/src/fraudgen/faults.py.md)


### F26 — `services/generator/src/fraudgen/producer.py`

**État :** à implémenter.

- **Rôle :** Adaptateur Kafka du simulateur.
- **Interface / données :** KafkaProducerAdapter.send(topic,key,value,headers); flush(timeout).
- **Logique :** ack callback, idempotence producteur et acks all ; key account_id pour raw, key transaction_id labels.
- **Fichiers liés :** F09 (`config/topics.yaml`), F22 (`services/generator/src/fraudgen/settings.py`), F23 (`services/generator/src/fraudgen/models.py`)
- **Acceptance :** Les messages sont visibles, erreurs remontées, app termine sans silent drop.
- **Fiche individuelle :** [F26](file-specs/services/generator/src/fraudgen/producer.py.md)


### F27 — `services/generator/src/fraudgen/main.py`

**État :** à implémenter.

- **Rôle :** Entrypoint CLI de génération.
- **Interface / données :** main(args); modes normal/fault/load, seed/rate/count, output run-summary.json.
- **Logique :** Réguler débit par horloge monotone ; produire labels indépendamment ; métriques d’erreurs.
- **Fichiers liés :** F22 (`services/generator/src/fraudgen/settings.py`), F24 (`services/generator/src/fraudgen/scenarios.py`), F25 (`services/generator/src/fraudgen/faults.py`), F26 (`services/generator/src/fraudgen/producer.py`)
- **Acceptance :** 100 événements attendus + défauts quantifiés, exit nonzero si delivery error.
- **Fiche individuelle :** [F27](file-specs/services/generator/src/fraudgen/main.py.md)


---

## Phase 04 — Streaming Flink

### F28 — `flink-jobs/pom.xml`

**État :** à implémenter.

- **Rôle :** Build Maven du job streaming et du writer.
- **Interface / données :** JDK/Flink runtime, connector Kafka, JSON parser/schema, Iceberg runtime compatible, JUnit, shade plugin.
- **Logique :** Marquer runtime Flink provided ; construire artefact jar avec dépendances compatibles ; pas de version latest.
- **Fichiers liés :** F05 (`contracts/transaction.schema.json`), F06 (`contracts/decision.schema.json`), F15 (`infra/flink/flink-conf.yaml`)
- **Acceptance :** mvn test/package et smoke dans cluster validés avant livraison.
- **Fiche individuelle :** [F28](file-specs/flink-jobs/pom.xml.md)


### F29 — `flink-jobs/src/main/java/com/fraudstream/config/JobConfig.java`

**État :** à implémenter.

- **Rôle :** Configuration de job et validations de démarrage.
- **Interface / données :** record JobConfig(brokers, topics, checkpointUri, parallelism, watermarkMs, idleMs, deliveryMode, ruleConfig).
- **Logique :** Lire env/config, valider nombres/URIs ; transactionalIdPrefix unique si mode transactional.
- **Fichiers liés :** F09 (`config/topics.yaml`), F10 (`config/rules-v1.json`), F15 (`infra/flink/flink-conf.yaml`)
- **Acceptance :** Config invalide refuse le lancement.
- **Fiche individuelle :** [F29](file-specs/flink-jobs/src/main/java/com/fraudstream/config/JobConfig.java.md)


### F30 — `flink-jobs/src/main/java/com/fraudstream/model/RawRecord.java`

**État :** à implémenter.

- **Rôle :** Envelope source durable.
- **Interface / données :** record RawRecord(byte[] payload,String topic,int partition,long offset,long brokerTimestamp).
- **Logique :** Préserver position même JSON invalide ; ne logguer aucun payload sensible.
- **Fichiers liés :** F07 (`contracts/rejected-event.schema.json`)
- **Acceptance :** Test de construction avec record invalide mais position connue.
- **Fiche individuelle :** [F30](file-specs/flink-jobs/src/main/java/com/fraudstream/model/RawRecord.java.md)


### F31 — `flink-jobs/src/main/java/com/fraudstream/model/Transaction.java`

**État :** à implémenter.

- **Rôle :** Modèle métier immuable de transaction validée.
- **Interface / données :** record Transaction(UUID id,String accountId,long eventTimeMs,long producedAtMs,long amountMinor,...,SourcePosition source).
- **Logique :** Éviter float monétaire ; timestamp parsé à UTC ; droit d’entrée seulement via parser.
- **Fichiers liés :** F05 (`contracts/transaction.schema.json`), F30 (`flink-jobs/src/main/java/com/fraudstream/model/RawRecord.java`)
- **Acceptance :** Unités, UUID et égalité hash métier correctes.
- **Fiche individuelle :** [F31](file-specs/flink-jobs/src/main/java/com/fraudstream/model/Transaction.java.md)


### F32 — `flink-jobs/src/main/java/com/fraudstream/model/Features.java`

**État :** à implémenter.

- **Rôle :** Features calculées sans regard vers le futur.
- **Interface / données :** record Features(int countPrior5m,long sumPrior5m,boolean newDevice,boolean countryChange,long amountMinor).
- **Logique :** Utiliser seulement événements observés antérieurs en temps métier ; définir ordre tie-break UUID.
- **Fichiers liés :** F31 (`flink-jobs/src/main/java/com/fraudstream/model/Transaction.java`)
- **Acceptance :** Cas hors ordre ne lit jamais un événement futur.
- **Fiche individuelle :** [F32](file-specs/flink-jobs/src/main/java/com/fraudstream/model/Features.java.md)


### F33 — `flink-jobs/src/main/java/com/fraudstream/model/Decision.java`

**État :** à implémenter.

- **Rôle :** Objet résultat immutable.
- **Interface / données :** record Decision(id, transactionId, rulesVersion, pipelineVersion, score, action, reasons, features, channel, inputHash, decisionHash, source,...).
- **Logique :** Hash canonique exclut horodatage calcul/commit et source technique ; action cohérente avec politique versionnée.
- **Fichiers liés :** F06 (`contracts/decision.schema.json`), F31 (`flink-jobs/src/main/java/com/fraudstream/model/Transaction.java`), F32 (`flink-jobs/src/main/java/com/fraudstream/model/Features.java`)
- **Acceptance :** Sérialisation valide et ID stable au replay.
- **Fiche individuelle :** [F33](file-specs/flink-jobs/src/main/java/com/fraudstream/model/Decision.java.md)


### F34 — `flink-jobs/src/main/java/com/fraudstream/model/RejectedEvent.java`

**État :** à implémenter.

- **Rôle :** Objet rejet ou retard.
- **Interface / données :** record RejectedEvent(source,errorCode,observedAt,watermark,payloadRef).
- **Logique :** Ne pas perdre coordonnées Kafka ; payload contrôlé, erreur bornée.
- **Fichiers liés :** F07 (`contracts/rejected-event.schema.json`), F30 (`flink-jobs/src/main/java/com/fraudstream/model/RawRecord.java`)
- **Acceptance :** Enveloppe valide même si parsing échoue.
- **Fiche individuelle :** [F34](file-specs/flink-jobs/src/main/java/com/fraudstream/model/RejectedEvent.java.md)


### F35 — `flink-jobs/src/main/java/com/fraudstream/source/RawKafkaDeserializer.java`

**État :** à implémenter.

- **Rôle :** Adaptation du ConsumerRecord Kafka en RawRecord.
- **Interface / données :** KafkaRecordDeserializationSchema<RawRecord>; deserialize(record, Collector).
- **Logique :** Ne pas parser ici ; copier bytes/headers nécessaires et métadonnées ; ne pas jeter de message.
- **Fichiers liés :** F30 (`flink-jobs/src/main/java/com/fraudstream/model/RawRecord.java`)
- **Acceptance :** Octets invalides atteignent validation et DLQ.
- **Fiche individuelle :** [F35](file-specs/flink-jobs/src/main/java/com/fraudstream/source/RawKafkaDeserializer.java.md)


### F36 — `flink-jobs/src/main/java/com/fraudstream/operator/ValidateTransaction.java`

**État :** à implémenter.

- **Rôle :** Validation et normalisation avant event-time.
- **Interface / données :** ProcessFunction<RawRecord, Transaction>; OutputTag<RejectedEvent> INVALID.
- **Logique :** JSON parse et schema, validation métier, date plausible et UTC ; invalides side output ; compteur par code borné.
- **Fichiers liés :** F05 (`contracts/transaction.schema.json`), F30 (`flink-jobs/src/main/java/com/fraudstream/model/RawRecord.java`), F31 (`flink-jobs/src/main/java/com/fraudstream/model/Transaction.java`), F34 (`flink-jobs/src/main/java/com/fraudstream/model/RejectedEvent.java`), F35 (`flink-jobs/src/main/java/com/fraudstream/source/RawKafkaDeserializer.java`)
- **Acceptance :** Message malformé suivi d’un valide ne fait pas tomber le job.
- **Fiche individuelle :** [F36](file-specs/flink-jobs/src/main/java/com/fraudstream/operator/ValidateTransaction.java.md)


### F37 — `flink-jobs/src/main/java/com/fraudstream/time/EventTimePolicy.java`

**État :** à implémenter.

- **Rôle :** Stratégie watermark et classification des événements tardifs.
- **Interface / données :** WatermarkStrategy<Transaction>; allowedOutOfOrder=10s et idleness=30s initialement.
- **Logique :** Attribuer eventTimeMs après validation ; vérifier timestamp > currentWatermark au score ; facteurs documentés.
- **Fichiers liés :** F29 (`flink-jobs/src/main/java/com/fraudstream/config/JobConfig.java`), F31 (`flink-jobs/src/main/java/com/fraudstream/model/Transaction.java`), F36 (`flink-jobs/src/main/java/com/fraudstream/operator/ValidateTransaction.java`)
- **Acceptance :** Partition inactive ne bloque pas indéfiniment les autres ; retards observés.
- **Fiche individuelle :** [F37](file-specs/flink-jobs/src/main/java/com/fraudstream/time/EventTimePolicy.java.md)


### F38 — `flink-jobs/src/main/java/com/fraudstream/state/AccountHistory.java`

**État :** à implémenter.

- **Rôle :** Abstraction logique historique et calcul de features.
- **Interface / données :** features(tx, observedPast); add(tx); evictBefore(cutoff).
- **Logique :** État borné 5 min + marge ; filtre strict timestamp/UUID ; cap par compte et métrique ; isoler logique pure testable.
- **Fichiers liés :** F31 (`flink-jobs/src/main/java/com/fraudstream/model/Transaction.java`), F32 (`flink-jobs/src/main/java/com/fraudstream/model/Features.java`)
- **Acceptance :** Comptes séparés, aucun futur, eviction correcte.
- **Fiche individuelle :** [F38](file-specs/flink-jobs/src/main/java/com/fraudstream/state/AccountHistory.java.md)


### F39 — `flink-jobs/src/main/java/com/fraudstream/rules/RuleSet.java`

**État :** à implémenter.

- **Rôle :** Parser/validator de config de scoring.
- **Interface / données :** load(path): RuleSet; version(), evaluate(Features): Evaluation(score,reasons,action).
- **Logique :** Poids et seuils versionnés, valeurs bornées, raisons déterministes ; aucune I/O bancaire.
- **Fichiers liés :** F10 (`config/rules-v1.json`), F32 (`flink-jobs/src/main/java/com/fraudstream/model/Features.java`), F33 (`flink-jobs/src/main/java/com/fraudstream/model/Decision.java`)
- **Acceptance :** Même features/config donnent même résultat.
- **Fiche individuelle :** [F39](file-specs/flink-jobs/src/main/java/com/fraudstream/rules/RuleSet.java.md)


### F40 — `flink-jobs/src/main/java/com/fraudstream/operator/AccountScoreFunction.java`

**État :** à implémenter.

- **Rôle :** Opérateur stateful principal.
- **Interface / données :** KeyedProcessFunction<String,Transaction,Decision>; MapState<UUID,Hash>, historique, timers; LATE/CONFLICT outputs.
- **Logique :** Check dedup par accountId ; hash mismatch quarantine ; late routing ; calcul avant mise à jour ; TTL 24h et cleanup event-time ; score online provisoire.
- **Fichiers liés :** F31 (`flink-jobs/src/main/java/com/fraudstream/model/Transaction.java`), F33 (`flink-jobs/src/main/java/com/fraudstream/model/Decision.java`), F34 (`flink-jobs/src/main/java/com/fraudstream/model/RejectedEvent.java`), F37 (`flink-jobs/src/main/java/com/fraudstream/time/EventTimePolicy.java`), F38 (`flink-jobs/src/main/java/com/fraudstream/state/AccountHistory.java`), F39 (`flink-jobs/src/main/java/com/fraudstream/rules/RuleSet.java`)
- **Acceptance :** Doublon exact sans seconde décision ; conflit isolé ; out-of-order correctement traité.
- **Fiche individuelle :** [F40](file-specs/flink-jobs/src/main/java/com/fraudstream/operator/AccountScoreFunction.java.md)


### F41 — `flink-jobs/src/main/java/com/fraudstream/sink/KafkaSinks.java`

**État :** à implémenter.

- **Rôle :** Factories des sinks scored/invalid/late.
- **Interface / données :** decisionSink(config), rejectedSink(topic); serializers et mode de livraison.
- **Logique :** Key transaction_id décision, position source DLQ ; at-least-once MVP, mode transactional distinct avec prefix unique et read_committed downstream.
- **Fichiers liés :** F06 (`contracts/decision.schema.json`), F07 (`contracts/rejected-event.schema.json`), F09 (`config/topics.yaml`), F29 (`flink-jobs/src/main/java/com/fraudstream/config/JobConfig.java`), F33 (`flink-jobs/src/main/java/com/fraudstream/model/Decision.java`), F34 (`flink-jobs/src/main/java/com/fraudstream/model/RejectedEvent.java`)
- **Acceptance :** Messages JSON conformes ; modes testés séparément et latence documentée.
- **Fiche individuelle :** [F41](file-specs/flink-jobs/src/main/java/com/fraudstream/sink/KafkaSinks.java.md)


### F42 — `flink-jobs/src/main/java/com/fraudstream/FraudStreamingJob.java`

**État :** à implémenter.

- **Rôle :** Composition du DAG streaming et entrypoint.
- **Interface / données :** main(args); source → validation → watermarks → keyBy(accountId) → score → sinks.
- **Logique :** Définir operator UIDs, checkpoint/restart, side outputs ; ne pas appeler PG dans l’opérateur.
- **Fichiers liés :** F29 (`flink-jobs/src/main/java/com/fraudstream/config/JobConfig.java`), F35 (`flink-jobs/src/main/java/com/fraudstream/source/RawKafkaDeserializer.java`), F36 (`flink-jobs/src/main/java/com/fraudstream/operator/ValidateTransaction.java`), F37 (`flink-jobs/src/main/java/com/fraudstream/time/EventTimePolicy.java`), F40 (`flink-jobs/src/main/java/com/fraudstream/operator/AccountScoreFunction.java`), F41 (`flink-jobs/src/main/java/com/fraudstream/sink/KafkaSinks.java`)
- **Acceptance :** Job démarre, traitement end-to-end et checkpoint visibles.
- **Fiche individuelle :** [F42](file-specs/flink-jobs/src/main/java/com/fraudstream/FraudStreamingJob.java.md)


### F43 — `infra/flink/submit_job.sh`

**État :** à implémenter.

- **Rôle :** Soumission contrôlée du jar.
- **Interface / données :** CLI Flink run avec class, jar et paramètres ; option savepoint explicite.
- **Logique :** Attendre cluster healthy ; détecter job déjà lancé ; exit en erreur ; ne pas démarrer deux writers identiques.
- **Fichiers liés :** F15 (`infra/flink/flink-conf.yaml`), F28 (`flink-jobs/pom.xml`), F42 (`flink-jobs/src/main/java/com/fraudstream/FraudStreamingJob.java`)
- **Acceptance :** Une exécution soumet le job ; relance n’engendre pas de doublon non contrôlé.
- **Fiche individuelle :** [F43](file-specs/infra/flink/submit_job.sh.md)


---

## Phase 05 — Projection idempotente

### F44 — `services/projector/pyproject.toml`

**État :** à implémenter.

- **Rôle :** Packaging consumer transactions.scored.
- **Interface / données :** Python, Kafka client, psycopg, jsonschema, prometheus-client.
- **Logique :** Entry point fraudprojector.main ; verrouiller dépendances.
- **Fichiers liés :** F06 (`contracts/decision.schema.json`)
- **Acceptance :** Import/installation propre.
- **Fiche individuelle :** [F44](file-specs/services/projector/pyproject.toml.md)


### F45 — `services/projector/Dockerfile`

**État :** à implémenter.

- **Rôle :** Image projector.
- **Interface / données :** Runtime Python pin, contrats, package, user non-root.
- **Logique :** Pas de secrets incorporés, health command, signal de fermeture.
- **Fichiers liés :** F44 (`services/projector/pyproject.toml`), F11 (`.env.example`)
- **Acceptance :** Container lance consumer correctement.
- **Fiche individuelle :** [F45](file-specs/services/projector/Dockerfile.md)


### F46 — `services/projector/src/fraudprojector/__init__.py`

**État :** à implémenter.

- **Rôle :** Racine package projector.
- **Interface / données :** Namespace et version.
- **Logique :** Import sans DB ou Kafka.
- **Fichiers liés :** F44 (`services/projector/pyproject.toml`)
- **Acceptance :** Aucun effet de bord.
- **Fiche individuelle :** [F46](file-specs/services/projector/src/fraudprojector/__init__.py.md)


### F47 — `services/projector/src/fraudprojector/settings.py`

**État :** à implémenter.

- **Rôle :** Configuration du consumer et DB.
- **Interface / données :** ProjectorSettings.from_env(): group, topic, DSN, isolation.level, poll timeout.
- **Logique :** Désactiver auto commit ; utiliser read_committed seulement si mode transactionnel ; config sûre.
- **Fichiers liés :** F09 (`config/topics.yaml`), F11 (`.env.example`), F44 (`services/projector/pyproject.toml`)
- **Acceptance :** Mauvais DSN et topic absents rapportés explicitement.
- **Fiche individuelle :** [F47](file-specs/services/projector/src/fraudprojector/settings.py.md)


### F48 — `services/projector/src/fraudprojector/repository.py`

**État :** à implémenter.

- **Rôle :** Projection PostgreSQL idempotente.
- **Interface / données :** apply(decision, position) → INSERTED/DUPLICATE/CONFLICT ; une transaction SQL.
- **Logique :** Vérifier canonical_input_hash et canonical_decision_hash, insérer identity, comparer hash, insérer decision/case si REVIEW/FLAG ; enregistrer conflit durable ; never overwrite.
- **Fichiers liés :** F16 (`db/migrations/001_serving.sql`), F06 (`contracts/decision.schema.json`), F47 (`services/projector/src/fraudprojector/settings.py`)
- **Acceptance :** Replay du même decision_id ne crée qu’une décision/cas ; crash SQL rollback.
- **Fiche individuelle :** [F48](file-specs/services/projector/src/fraudprojector/repository.py.md)


### F49 — `services/projector/src/fraudprojector/consumer.py`

**État :** à implémenter.

- **Rôle :** Boucle Kafka et commits d’offset.
- **Interface / données :** run(consumer, repository); process(message).
- **Logique :** Valider contrat ; commit offset après DB commit ou traitement erreur durable explicite ; retries/backoff et pause partition ; jamais acquitter un write échoué.
- **Fichiers liés :** F06 (`contracts/decision.schema.json`), F47 (`services/projector/src/fraudprojector/settings.py`), F48 (`services/projector/src/fraudprojector/repository.py`)
- **Acceptance :** Crash après DB commit avant offset commit = retry idempotent.
- **Fiche individuelle :** [F49](file-specs/services/projector/src/fraudprojector/consumer.py.md)


### F50 — `services/projector/src/fraudprojector/metrics.py`

**État :** à implémenter.

- **Rôle :** Mesures techniques de projection.
- **Interface / données :** record_commit(produced_at, scored_at, now), counters, lag observation.
- **Logique :** Histograms latence E2E, conflicts, db errors ; labels basse cardinalité.
- **Fichiers liés :** F48 (`services/projector/src/fraudprojector/repository.py`)
- **Acceptance :** Mesure jusqu’au commit et pas seulement score.
- **Fiche individuelle :** [F50](file-specs/services/projector/src/fraudprojector/metrics.py.md)


### F51 — `services/projector/src/fraudprojector/main.py`

**État :** à implémenter.

- **Rôle :** Bootstrap consumer + signal handling.
- **Interface / données :** main(); composer settings/repository/consumer/metrics.
- **Logique :** Gérer SIGTERM, close propre après dernier offset sûr ; readiness vraie si DB et Kafka disponibles.
- **Fichiers liés :** F47 (`services/projector/src/fraudprojector/settings.py`), F48 (`services/projector/src/fraudprojector/repository.py`), F49 (`services/projector/src/fraudprojector/consumer.py`), F50 (`services/projector/src/fraudprojector/metrics.py`)
- **Acceptance :** Shutdown sans offset prématuré.
- **Fiche individuelle :** [F51](file-specs/services/projector/src/fraudprojector/main.py.md)


---

## Phase 06 — API et interface

### F52 — `services/api/pyproject.toml`

**État :** à implémenter.

- **Rôle :** Packaging FastAPI.
- **Interface / données :** fastapi, pydantic, psycopg/pool, uvicorn, pytest, httpx.
- **Logique :** Dépendances bornées/lock ; entrypoint uvicorn.
- **Fichiers liés :** F16 (`db/migrations/001_serving.sql`)
- **Acceptance :** Installation et import app réussis.
- **Fiche individuelle :** [F52](file-specs/services/api/pyproject.toml.md)


### F53 — `services/api/Dockerfile`

**État :** à implémenter.

- **Rôle :** Image API de serving.
- **Interface / données :** Base pin, compte non-root, app et migrations externes.
- **Logique :** Ne pas embarquer secrets, limiter ports ; healthcheck /health/ready.
- **Fichiers liés :** F52 (`services/api/pyproject.toml`), F13 (`infra/compose.yml`)
- **Acceptance :** Container prêt après PG et migrations.
- **Fiche individuelle :** [F53](file-specs/services/api/Dockerfile.md)


### F54 — `services/api/src/fraud_api/__init__.py`

**État :** à implémenter.

- **Rôle :** Namespace Python de l’API.
- **Interface / données :** Package marker.
- **Logique :** Pas de connexion DB à import.
- **Fichiers liés :** F52 (`services/api/pyproject.toml`)
- **Acceptance :** Import isolé.
- **Fiche individuelle :** [F54](file-specs/services/api/src/fraud_api/__init__.py.md)


### F55 — `services/api/src/fraud_api/settings.py`

**État :** à implémenter.

- **Rôle :** Configuration d’API.
- **Interface / données :** Settings: DSN, page_limit, auth_mode, timeout, log level.
- **Logique :** Validation startup ; secret JWT fourni hors Git ; auth démo clairement limitée.
- **Fichiers liés :** F11 (`.env.example`), F52 (`services/api/pyproject.toml`)
- **Acceptance :** Config invalide empêche readiness.
- **Fiche individuelle :** [F55](file-specs/services/api/src/fraud_api/settings.py.md)


### F56 — `services/api/src/fraud_api/schemas.py`

**État :** à implémenter.

- **Rôle :** Schémas HTTP request/response.
- **Interface / données :** DecisionView, CaseView, CasePatch(expected_version,status,assignee), Page, KpiWindow.
- **Logique :** Types et pagination bornés ; pas de champs réservés/PII.
- **Fichiers liés :** F06 (`contracts/decision.schema.json`), F16 (`db/migrations/001_serving.sql`)
- **Acceptance :** OpenAPI contient modèles cohérents et validation 422.
- **Fiche individuelle :** [F56](file-specs/services/api/src/fraud_api/schemas.py.md)


### F57 — `services/api/src/fraud_api/security.py`

**État :** à implémenter.

- **Rôle :** Contrôle d’identité et rôle.
- **Interface / données :** current_principal(token); require_role(analyst/engineer).
- **Logique :** Vérifier signature, expiration et audience avec provider choisi ; pas de confiance en headers client.
- **Fichiers liés :** F55 (`services/api/src/fraud_api/settings.py`)
- **Acceptance :** Accès anonyme interdit hors health et mode synthétique explicite.
- **Fiche individuelle :** [F57](file-specs/services/api/src/fraud_api/security.py.md)


### F58 — `services/api/src/fraud_api/repository.py`

**État :** à implémenter.

- **Rôle :** Queries paginées et audit métier.
- **Interface / données :** list_decisions(cursor,filters), get_decision(id), list_cases, transition_case(expected_version), kpis(window).
- **Logique :** SQL paramétré ; keyset(event_time,id) ; optimistic concurrency et case_audit dans transaction.
- **Fichiers liés :** F16 (`db/migrations/001_serving.sql`), F17 (`db/migrations/002_case_outbox.sql`), F55 (`services/api/src/fraud_api/settings.py`), F56 (`services/api/src/fraud_api/schemas.py`)
- **Acceptance :** Concurrence double update → un 409 ; pas de SQL injection.
- **Fiche individuelle :** [F58](file-specs/services/api/src/fraud_api/repository.py.md)


### F59 — `services/api/src/fraud_api/routes.py`

**État :** à implémenter.

- **Rôle :** Routes métier et status HTTP.
- **Interface / données :** GET /v1/decisions, /cases, /kpis; PATCH /v1/cases/{id}.
- **Logique :** Auth obligatoire, cursor opaque, 404/409/422/503, réponse typée.
- **Fichiers liés :** F56 (`services/api/src/fraud_api/schemas.py`), F57 (`services/api/src/fraud_api/security.py`), F58 (`services/api/src/fraud_api/repository.py`)
- **Acceptance :** Contrat HTTP testé pour happy path et erreur.
- **Fiche individuelle :** [F59](file-specs/services/api/src/fraud_api/routes.py.md)


### F60 — `services/api/src/fraud_api/main.py`

**État :** à implémenter.

- **Rôle :** Factory de FastAPI et health.
- **Interface / données :** create_app(settings), /health/live, /health/ready.
- **Logique :** Lifespan pool, router, error mapping ; readiness test dépendances critiques.
- **Fichiers liés :** F55 (`services/api/src/fraud_api/settings.py`), F59 (`services/api/src/fraud_api/routes.py`)
- **Acceptance :** App testable avec repository fake et startup réel.
- **Fiche individuelle :** [F60](file-specs/services/api/src/fraud_api/main.py.md)


### F61 — `services/ui/pyproject.toml`

**État :** à implémenter.

- **Rôle :** Packaging Streamlit.
- **Interface / données :** streamlit, httpx, pandas ; version pin et commande streamlit run.
- **Logique :** UI consomme API, pas PG.
- **Fichiers liés :** F59 (`services/api/src/fraud_api/routes.py`)
- **Acceptance :** Install et démarrage sans credentials PG.
- **Fiche individuelle :** [F61](file-specs/services/ui/pyproject.toml.md)


### F62 — `services/ui/Dockerfile`

**État :** à implémenter.

- **Rôle :** Image de restitution.
- **Interface / données :** App Streamlit, non-root, endpoint API injecté.
- **Logique :** Port local, health, pas de secrets DB.
- **Fichiers liés :** F61 (`services/ui/pyproject.toml`)
- **Acceptance :** UI disponible lorsque API ready.
- **Fiche individuelle :** [F62](file-specs/services/ui/Dockerfile.md)


### F63 — `services/ui/app.py`

**État :** à implémenter.

- **Rôle :** Dashboard analyste temps réel.
- **Interface / données :** API GET KPIs/decisions/cases, PATCH status via client.
- **Logique :** Refresh cadencé, filtres, détail raisons/features/cas, présentation latence & lag ; gérer indisponibilité.
- **Fichiers liés :** F59 (`services/api/src/fraud_api/routes.py`), F61 (`services/ui/pyproject.toml`)
- **Acceptance :** Une décision simulée apparaît, modification avec 409 visible.
- **Fiche individuelle :** [F63](file-specs/services/ui/app.py.md)


---

## Phase 07 — Tests MVP

### F64 — `tests/fixtures/transactions.jsonl`

**État :** à implémenter.

- **Rôle :** Cas d’essai reproductibles de flux.
- **Interface / données :** Valides, doublons exacts, conflit, out-of-order, late en séquence annotée séparée.
- **Logique :** Horodatages et IDs stables ; injecteur crée malformation brute hors JSONL.
- **Fichiers liés :** F05 (`contracts/transaction.schema.json`), F07 (`contracts/rejected-event.schema.json`), F08 (`contracts/label.schema.json`)
- **Acceptance :** Tests savent quelle décision/rejet est attendu.
- **Fiche individuelle :** [F64](file-specs/tests/fixtures/transactions.jsonl.md)


### F65 — `flink-jobs/src/test/java/com/fraudstream/RuleSetTest.java`

**État :** à implémenter.

- **Rôle :** Tests unitaires policy score.
- **Interface / données :** Fixtures features et RuleSet.evaluate.
- **Logique :** Cas seuils, score max, raisons, mauvais config.
- **Fichiers liés :** F39 (`flink-jobs/src/main/java/com/fraudstream/rules/RuleSet.java`), F10 (`config/rules-v1.json`)
- **Acceptance :** JUnit passe sans cluster.
- **Fiche individuelle :** [F65](file-specs/flink-jobs/src/test/java/com/fraudstream/RuleSetTest.java.md)


### F66 — `flink-jobs/src/test/java/com/fraudstream/AccountScoreFunctionTest.java`

**État :** à implémenter.

- **Rôle :** Tests du state et du temps événementiel.
- **Interface / données :** Harness compatible Flink ou MiniCluster ; suites F01-F06.
- **Logique :** Émettre timestamps contrôlés ; vérifier dedup, conflit, late, no future et eviction.
- **Fichiers liés :** F40 (`flink-jobs/src/main/java/com/fraudstream/operator/AccountScoreFunction.java`), F64 (`tests/fixtures/transactions.jsonl`)
- **Acceptance :** Toutes les sorties et état sont déterministes dans données de test.
- **Fiche individuelle :** [F66](file-specs/flink-jobs/src/test/java/com/fraudstream/AccountScoreFunctionTest.java.md)


### F67 — `tests/integration/test_projector.py`

**État :** à implémenter.

- **Rôle :** Tests Kafka→PG et idempotence.
- **Interface / données :** Fixture DB/migration, scored message et processus projector.
- **Logique :** Replay, hash mismatch, failure database, crash après commit ; assertions SQL.
- **Fichiers liés :** F48 (`services/projector/src/fraudprojector/repository.py`), F49 (`services/projector/src/fraudprojector/consumer.py`), F64 (`tests/fixtures/transactions.jsonl`)
- **Acceptance :** Une seule décision/cas, conflits persistés et offset sûr.
- **Fiche individuelle :** [F67](file-specs/tests/integration/test_projector.py.md)


### F68 — `tests/integration/test_api.py`

**État :** à implémenter.

- **Rôle :** Tests du contrat HTTP.
- **Interface / données :** FastAPI TestClient + DB test, principal fake contrôlé.
- **Logique :** GET paginé, statut de cas, 401/403, 409, 503.
- **Fichiers liés :** F59 (`services/api/src/fraud_api/routes.py`), F60 (`services/api/src/fraud_api/main.py`)
- **Acceptance :** Aucune route métier sans auth ; réponses conformes.
- **Fiche individuelle :** [F68](file-specs/tests/integration/test_api.py.md)


### F69 — `tests/e2e/test_pipeline.py`

**État :** à implémenter.

- **Rôle :** Validation système complet.
- **Interface / données :** Générateur → Kafka → Flink → projector → API ; attendre condition bornée.
- **Logique :** Injecter run_id de test, comparer transactions valides et rejets ; ne pas sleep arbitraire.
- **Fichiers liés :** F27 (`services/generator/src/fraudgen/main.py`), F42 (`flink-jobs/src/main/java/com/fraudstream/FraudStreamingJob.java`), F51 (`services/projector/src/fraudprojector/main.py`), F60 (`services/api/src/fraud_api/main.py`), F64 (`tests/fixtures/transactions.jsonl`)
- **Acceptance :** N valides distinctes → N décisions et rejets attendus.
- **Fiche individuelle :** [F69](file-specs/tests/e2e/test_pipeline.py.md)


---

## Phase 08 — Lakehouse

### F70 — `infra/compose.analytics.yml`

**État :** à implémenter.

- **Rôle :** Extension Lakehouse et analytics.
- **Interface / données :** MinIO, catalogue REST, Trino, lake-writer job, dbt, Airflow.
- **Logique :** Partager même catalogue/S3 ; volumes et health ; modèle séparé du core.
- **Fichiers liés :** F13 (`infra/compose.yml`), F11 (`.env.example`)
- **Acceptance :** Compose analytics démarre sans bloquer les décisions en ligne.
- **Fiche individuelle :** [F70](file-specs/infra/compose.analytics.yml.md)


### F71 — `infra/minio/init_buckets.sh`

**État :** à implémenter.

- **Rôle :** Provisionnement stockage objet.
- **Interface / données :** Buckets warehouse, checkpoints éventuellement, artifacts ; endpoint/user via env.
- **Logique :** Idempotent ; buckets privés et credentials services ; pas de purge automatique.
- **Fichiers liés :** F70 (`infra/compose.analytics.yml`), F11 (`.env.example`)
- **Acceptance :** Relance ne supprime aucune donnée.
- **Fiche individuelle :** [F71](file-specs/infra/minio/init_buckets.sh.md)


### F72 — `infra/iceberg/catalog.yaml`

**État :** à implémenter.

- **Rôle :** Configuration du service catalogue REST choisi.
- **Interface / données :** Warehouse URI, endpoint S3, auth, métadonnées durables (selon implementation).
- **Logique :** Fixer implémentation/version compatible avec Flink et Trino ; tester create/write/read avant code métier.
- **Fichiers liés :** F70 (`infra/compose.analytics.yml`), F71 (`infra/minio/init_buckets.sh`)
- **Acceptance :** Même table visible des deux moteurs.
- **Fiche individuelle :** [F72](file-specs/infra/iceberg/catalog.yaml.md)


### F73 — `infra/trino/catalog/iceberg.properties`

**État :** à implémenter.

- **Rôle :** Catalogue Trino pour Iceberg.
- **Interface / données :** connector.name=iceberg, REST catalog URI, stockage S3 et path-style selon version.
- **Logique :** Variables secrets non commitées ; ne pas créer catalogue indépendant divergent.
- **Fichiers liés :** F72 (`infra/iceberg/catalog.yaml`)
- **Acceptance :** SELECT sur table écrite par Flink réussit.
- **Fiche individuelle :** [F73](file-specs/infra/trino/catalog/iceberg.properties.md)


### F74 — `lakehouse/ddl/001_tables.sql`

**État :** à implémenter.

- **Rôle :** DDL logique Bronze/Silver.
- **Interface / données :** raw_messages, rejected_messages, scored_observations, late_transactions, labels (types et partitions).
- **Logique :** Conserver position source, partition par jour UTC ; append-only, schéma versionné ; pas de PK physique prétendue.
- **Fichiers liés :** F05 (`contracts/transaction.schema.json`), F06 (`contracts/decision.schema.json`), F07 (`contracts/rejected-event.schema.json`), F08 (`contracts/label.schema.json`), F72 (`infra/iceberg/catalog.yaml`)
- **Acceptance :** Trino lit toutes tables avec types et dates corrects.
- **Fiche individuelle :** [F74](file-specs/lakehouse/ddl/001_tables.sql.md)


### F75 — `flink-jobs/src/main/java/com/fraudstream/lake/LakeWriterJob.java`

**État :** à implémenter.

- **Rôle :** Job d’archivage indépendant.
- **Interface / données :** main(args); Kafka raw/scored/reject/late/labels → Iceberg sinks par table.
- **Logique :** Checkpoints propres, metadata offsets et run_id ; stockage durable ; raw reste bytes ; aucune atomicité cross-table annoncée.
- **Fichiers liés :** F28 (`flink-jobs/pom.xml`), F29 (`flink-jobs/src/main/java/com/fraudstream/config/JobConfig.java`), F35 (`flink-jobs/src/main/java/com/fraudstream/source/RawKafkaDeserializer.java`), F74 (`lakehouse/ddl/001_tables.sql`)
- **Acceptance :** Writer restart réconcilié ; retard n’affecte pas serving.
- **Fiche individuelle :** [F75](file-specs/flink-jobs/src/main/java/com/fraudstream/lake/LakeWriterJob.java.md)


---

## Phase 09 — Analytics & orchestration

### F76 — `analytics/dbt/dbt_project.yml`

**État :** à implémenter.

- **Rôle :** Projet dbt analytique.
- **Interface / données :** Models staging/intermediate/marts, tests, docs.
- **Logique :** Sélection phases, conventions noms/partitions ; profile Trino séparé.
- **Fichiers liés :** F73 (`infra/trino/catalog/iceberg.properties`), F74 (`lakehouse/ddl/001_tables.sql`)
- **Acceptance :** dbt parse et build sur tables démo.
- **Fiche individuelle :** [F76](file-specs/analytics/dbt/dbt_project.yml.md)


### F77 — `analytics/dbt/profiles.yml.example`

**État :** à implémenter.

- **Rôle :** Configuration connexion dbt/Trino.
- **Interface / données :** host, port, catalog, schema, auth vars env.
- **Logique :** Aucun mot de passe ; timeout adapté ; local vs remote.
- **Fichiers liés :** F73 (`infra/trino/catalog/iceberg.properties`), F76 (`analytics/dbt/dbt_project.yml`)
- **Acceptance :** Connexion dbt debug après infrastructure.
- **Fiche individuelle :** [F77](file-specs/analytics/dbt/profiles.yml.example.md)


### F78 — `analytics/dbt/models/sources.yml`

**État :** à implémenter.

- **Rôle :** Déclaration sources et freshness.
- **Interface / données :** Iceberg Bronze/Silver, loaded_at_field si pertinent, tests clés.
- **Logique :** Documenter grains, nullable et timestamps ; freshness ne remplace pas reconciliation.
- **Fichiers liés :** F74 (`lakehouse/ddl/001_tables.sql`), F76 (`analytics/dbt/dbt_project.yml`)
- **Acceptance :** dbt source freshness retourne statut attendu.
- **Fiche individuelle :** [F78](file-specs/analytics/dbt/models/sources.yml.md)


### F79 — `analytics/dbt/models/staging/stg_decisions.sql`

**État :** à implémenter.

- **Rôle :** Nettoyage observations de décision.
- **Interface / données :** SELECT des scored_observations ; cast states, event day, versions, source positions.
- **Logique :** Garder brut immutable, signaler valeurs invalides ; aucune écrasement de hash différent.
- **Fichiers liés :** F74 (`lakehouse/ddl/001_tables.sql`), F78 (`analytics/dbt/models/sources.yml`)
- **Acceptance :** Schéma canonique stable et score borné.
- **Fiche individuelle :** [F79](file-specs/analytics/dbt/models/staging/stg_decisions.sql.md)


### F80 — `analytics/dbt/models/intermediate/int_decisions_canonical.sql`

**État :** à implémenter.

- **Rôle :** Dédoublonnage analytique et conflits.
- **Interface / données :** one row/decision_id avec hash métier ; conflict flag et first observed.
- **Logique :** Dédupliquer observations exactes ; isoler hash divergents avant KPIs ; vue/rebuild partition MVP.
- **Fichiers liés :** F79 (`analytics/dbt/models/staging/stg_decisions.sql`)
- **Acceptance :** N observations même ID/hash = 1 décision ; conflits exclus et comptés.
- **Fiche individuelle :** [F80](file-specs/analytics/dbt/models/intermediate/int_decisions_canonical.sql.md)


### F81 — `analytics/dbt/models/marts/fraud_hourly.sql`

**État :** à implémenter.

- **Rôle :** KPIs par heure/canal.
- **Interface / données :** grain event_hour × channel × rules_version ; tx_count, review_count, flag_count, avg_score.
- **Logique :** Calculer dénominateur et UTC ; différencier score et fraude confirmée.
- **Fichiers liés :** F80 (`analytics/dbt/models/intermediate/int_decisions_canonical.sql`)
- **Acceptance :** Totaux match dataset de contrôle.
- **Fiche individuelle :** [F81](file-specs/analytics/dbt/models/marts/fraud_hourly.sql.md)


### F82 — `analytics/dbt/models/marts/rule_performance.sql`

**État :** à implémenter.

- **Rôle :** Évaluation label as-of.
- **Interface / données :** Jointure décision ↔ label disponible à date d’évaluation ; TP/FP/FN/TN, precision/recall.
- **Logique :** Pas de leakage ; métriques nulles si dénominateur zéro ; reporting par version.
- **Fichiers liés :** F08 (`contracts/label.schema.json`), F80 (`analytics/dbt/models/intermediate/int_decisions_canonical.sql`)
- **Acceptance :** Valeurs vérifiées sur fixtures synthétiques annotées.
- **Fiche individuelle :** [F82](file-specs/analytics/dbt/models/marts/rule_performance.sql.md)


### F83 — `analytics/dbt/models/marts/data_quality_daily.sql`

**État :** à implémenter.

- **Rôle :** Mesures DQ et réconciliation.
- **Interface / données :** grain jour × topic ; invalid, late, conflicts, duplicates, lag/unknown.
- **Logique :** Différencier rejets des transactions valides ; positions Kafka distinctes ; volumes incomplets signalés.
- **Fichiers liés :** F74 (`lakehouse/ddl/001_tables.sql`), F80 (`analytics/dbt/models/intermediate/int_decisions_canonical.sql`)
- **Acceptance :** Bilan des défauts injectés cohérent avec journal de test.
- **Fiche individuelle :** [F83](file-specs/analytics/dbt/models/marts/data_quality_daily.sql.md)


### F84 — `analytics/dbt/models/schema.yml`

**État :** à implémenter.

- **Rôle :** Tests de modèle et dictionnaire analytique.
- **Interface / données :** Tests not_null/unique/accepted_values, relationships pertinentes et descriptions grains.
- **Logique :** Tester canonical ID unique, actions, score ; singular test pour conflits non comptés.
- **Fichiers liés :** F80 (`analytics/dbt/models/intermediate/int_decisions_canonical.sql`), F81 (`analytics/dbt/models/marts/fraud_hourly.sql`), F82 (`analytics/dbt/models/marts/rule_performance.sql`), F83 (`analytics/dbt/models/marts/data_quality_daily.sql`)
- **Acceptance :** dbt test échoue sur fixture dupliquée/conflictuelle.
- **Fiche individuelle :** [F84](file-specs/analytics/dbt/models/schema.yml.md)


### F85 — `orchestration/requirements.txt`

**État :** à implémenter.

- **Rôle :** Dépendances image Airflow batch.
- **Interface / données :** Adapter dbt/Trino et DB client, contraintes compatibles Airflow ; pin après test.
- **Logique :** Séparer runtime Airflow du backend web.
- **Fichiers liés :** F76 (`analytics/dbt/dbt_project.yml`)
- **Acceptance :** Installation reproductible et DAGs importables.
- **Fiche individuelle :** [F85](file-specs/orchestration/requirements.txt.md)


### F86 — `orchestration/dags/hourly_gold.py`

**État :** à implémenter.

- **Rôle :** DAG batch dbt.
- **Interface / données :** schedule horaire, dag run partition UTC → dbt build → qualité.
- **Logique :** Tâches idempotentes, intervalle logique data_interval, retries bornés ; pas de hot path.
- **Fichiers liés :** F81 (`analytics/dbt/models/marts/fraud_hourly.sql`), F82 (`analytics/dbt/models/marts/rule_performance.sql`), F83 (`analytics/dbt/models/marts/data_quality_daily.sql`), F84 (`analytics/dbt/models/schema.yml`), F85 (`orchestration/requirements.txt`)
- **Acceptance :** Relance même intervalle ne double pas KPIs.
- **Fiche individuelle :** [F86](file-specs/orchestration/dags/hourly_gold.py.md)


### F87 — `orchestration/dags/daily_reconciliation.py`

**État :** à implémenter.

- **Rôle :** Réconciliation Kafka/Lake/PG.
- **Interface / données :** Lire manifest positions, canonical decisions et PG IDs ; écrire rapport par jour.
- **Logique :** Expliquer missing, DLQ, late, duplicate, backlog ; ne pas rescorer online silencieusement.
- **Fichiers liés :** F48 (`services/projector/src/fraudprojector/repository.py`), F74 (`lakehouse/ddl/001_tables.sql`), F80 (`analytics/dbt/models/intermediate/int_decisions_canonical.sql`), F85 (`orchestration/requirements.txt`)
- **Acceptance :** Écart injecté détecté avec cause documentée.
- **Fiche individuelle :** [F87](file-specs/orchestration/dags/daily_reconciliation.py.md)


### F88 — `orchestration/dags/iceberg_maintenance.py`

**État :** à implémenter.

- **Rôle :** Maintenance table format.
- **Interface / données :** Compaction et expiration snapshots selon politique de rétention, opérations catalog contrôlées.
- **Logique :** Prévisualiser/allowlist tables ; jamais effacer fichier référencé ou checkpoint ; audit.
- **Fichiers liés :** F72 (`infra/iceberg/catalog.yaml`), F74 (`lakehouse/ddl/001_tables.sql`), F85 (`orchestration/requirements.txt`)
- **Acceptance :** Exécution sur environnement de test préserve lecture récente.
- **Fiche individuelle :** [F88](file-specs/orchestration/dags/iceberg_maintenance.py.md)


---

## Phase 10 — Observabilité, CI & benchmark

### F89 — `infra/compose.observability.yml`

**État :** à implémenter.

- **Rôle :** Stack métriques indépendante.
- **Interface / données :** Prometheus, Grafana, exporters, réseau commun ; pas d’accès public par défaut.
- **Logique :** Volumes dashboards, configurations provisionnées ; health et secrets.
- **Fichiers liés :** F13 (`infra/compose.yml`), F50 (`services/projector/src/fraudprojector/metrics.py`)
- **Acceptance :** Dashboard lit métriques réelles et services core restent indépendants.
- **Fiche individuelle :** [F89](file-specs/infra/compose.observability.yml.md)


### F90 — `infra/prometheus/prometheus.yml`

**État :** à implémenter.

- **Rôle :** Scrape targets et intervalles.
- **Interface / données :** Flink reporter, projector, API si instrumentée, exporters ; labels service/environment.
- **Logique :** Intervals adaptés, no high-cardinality IDs ; alert configuration.
- **Fichiers liés :** F15 (`infra/flink/flink-conf.yaml`), F50 (`services/projector/src/fraudprojector/metrics.py`), F89 (`infra/compose.observability.yml`)
- **Acceptance :** Targets up ; histogram quantiles calculables.
- **Fiche individuelle :** [F90](file-specs/infra/prometheus/prometheus.yml.md)


### F91 — `infra/prometheus/alerts.yml`

**État :** à implémenter.

- **Rôle :** Règles d’alerte d’exploitation.
- **Interface / données :** Checkpoint fail, lag durable, projection conflicts, elevated latency, service down.
- **Logique :** Seuils lab configurables, fenêtres for, annotations runbook ; métriques manquantes traitées.
- **Fichiers liés :** F04 (`docs/runbook.md`), F90 (`infra/prometheus/prometheus.yml`)
- **Acceptance :** Injection de panne déclenche alerte et résolution visible.
- **Fiche individuelle :** [F91](file-specs/infra/prometheus/alerts.yml.md)


### F92 — `infra/grafana/dashboards/fraudstream.json`

**État :** à implémenter.

- **Rôle :** Dashboard technique versionné.
- **Interface / données :** Débit, p50/p95/p99 E2E, lag, rejets, checkpoint duration/failures.
- **Logique :** Variables environment, unités claires et fenêtre ; aucun chiffre hardcodé comme résultat.
- **Fichiers liés :** F90 (`infra/prometheus/prometheus.yml`), F91 (`infra/prometheus/alerts.yml`)
- **Acceptance :** Dashboard importable, panels alimentés par Prometheus.
- **Fiche individuelle :** [F92](file-specs/infra/grafana/dashboards/fraudstream.json.md)


### F93 — `tests/load/benchmark.py`

**État :** à implémenter.

- **Rôle :** Test de charge et rapport mesuré.
- **Interface / données :** run(rate=100/500, duration), mesurer produced→persisted et throughput, system metrics.
- **Logique :** Warmup puis steady state ; charger labels séparément ; capturer erreurs et percentiles.
- **Fichiers liés :** F27 (`services/generator/src/fraudgen/main.py`), F50 (`services/projector/src/fraudprojector/metrics.py`), F69 (`tests/e2e/test_pipeline.py`)
- **Acceptance :** Rapport JSON/Markdown avec matériel, versions et SLO pass/fail.
- **Fiche individuelle :** [F93](file-specs/tests/load/benchmark.py.md)


### F94 — `tests/chaos/test_recovery.py`

**État :** à implémenter.

- **Rôle :** Scénarios panne contrôlés.
- **Interface / données :** Kill/restart TaskManager, stopper PG, stopper consumer post-commit, restaurer.
- **Logique :** Vérifier backlog, replay/restore, absence de perte logique après stabilisation ; nettoyage fixture.
- **Fichiers liés :** F04 (`docs/runbook.md`), F42 (`flink-jobs/src/main/java/com/fraudstream/FraudStreamingJob.java`), F67 (`tests/integration/test_projector.py`), F69 (`tests/e2e/test_pipeline.py`)
- **Acceptance :** Résumé des IDs attendus/observés, recovery time réel.
- **Fiche individuelle :** [F94](file-specs/tests/chaos/test_recovery.py.md)


### F95 — `.github/workflows/ci.yml`

**État :** à implémenter.

- **Rôle :** CI lint/build/test.
- **Interface / données :** Validation JSON schemas, Python unit, Maven tests, compose config, intégration séparée.
- **Logique :** Ne pas publier images avec tests en échec ; secrets CI dédiés ; pas de charge destructive sur PR.
- **Fichiers liés :** F05 (`contracts/transaction.schema.json`), F19 (`services/generator/pyproject.toml`), F28 (`flink-jobs/pom.xml`), F44 (`services/projector/pyproject.toml`), F52 (`services/api/pyproject.toml`), F65 (`flink-jobs/src/test/java/com/fraudstream/RuleSetTest.java`), F66 (`flink-jobs/src/test/java/com/fraudstream/AccountScoreFunctionTest.java`), F67 (`tests/integration/test_projector.py`), F68 (`tests/integration/test_api.py`)
- **Acceptance :** Un commit invalidant schéma ou code bloque pipeline.
- **Fiche individuelle :** [F95](file-specs/.github/workflows/ci.yml.md)


### F96 — `docs/benchmark.md`

**État :** à implémenter.

- **Rôle :** Template de rapport et limites.
- **Interface / données :** Matériel, versions, paramétrage Flink, débit, CPU/RAM, p95/p99, transactions visibles, mode delivery.
- **Logique :** Mettre N/A tant que non mesuré ; comparer baseline et transactional, indiquer coût de checkpoint.
- **Fichiers liés :** F93 (`tests/load/benchmark.py`), F94 (`tests/chaos/test_recovery.py`)
- **Acceptance :** Aucun chiffre de performance inventé.
- **Fiche individuelle :** [F96](file-specs/docs/benchmark.md.md)


### F97 — `services/projector/src/fraudprojector/outbox_publisher.py`

**État :** à implémenter.

- **Rôle :** Option V3 : relay des changements de cas vers Kafka.
- **Interface / données :** publish_pending(limit) → report ; table outbox et topic fraud.cases.events.v1.
- **Logique :** Claim avec lease, publier ID stable, marquer après ack ; consommateur aval idempotent ; cette option ne bloque pas la politique de cas MVP.
- **Fichiers liés :** F09 (`config/topics.yaml`), F17 (`db/migrations/002_case_outbox.sql`), F47 (`services/projector/src/fraudprojector/settings.py`)
- **Acceptance :** Crash publish-before-mark entraîne retry sans double effet aval.
- **Fiche individuelle :** [F97](file-specs/services/projector/src/fraudprojector/outbox_publisher.py.md)

