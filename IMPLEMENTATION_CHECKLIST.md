# FraudStream — liste des tickets de développement

> Utiliser le catalogue comme source de vérité. Ne pas inventer la réussite d'un test.

## Phase 01 — Contrats et décisions
- [ ] **F01** `README.md` — Point d’entrée du dépôt et parcours de reproduction. (État initial : à implémenter). Critère : Un nouveau développeur sait démarrer le MVP et reproduire la démo sans lire le code.
- [ ] **F02** `docs/architecture.md` — Architecture logique, physique et frontières de responsabilité. (État initial : à implémenter). Critère : Le schéma identifie chaque service, topic, base et sens des flux.
- [ ] **F03** `docs/adr/0001-streaming-and-consistency.md` — Registre des décisions techniques. (État initial : à implémenter). Critère : Les garanties sont correctement limitées à chaque frontière.
- [ ] **F04** `docs/runbook.md` — Procédure de récupération et incidents de démonstration. (État initial : à implémenter). Critère : Un autre développeur peut suivre une panne et produire un rapport.
- [ ] **F05** `contracts/transaction.schema.json` — Contrat canonique d’une transaction valide. (État initial : starter fourni). Critère : Les fixtures valides passent, les cas invalides échouent.
- [ ] **F06** `contracts/decision.schema.json` — Contrat du message de décision calculé. (État initial : starter fourni). Critère : Une décision conforme peut être ingérée par projector ; conflit de contenu détectable.
- [ ] **F07** `contracts/rejected-event.schema.json` — Contrat commun DLQ et late topic. (État initial : starter fourni). Critère : Un rejet est traçable jusqu’à la source et rejouable selon runbook.
- [ ] **F08** `contracts/label.schema.json` — Contrat indépendant de vérité terrain synthétique. (État initial : starter fourni). Critère : Impossible de joindre le label au flux online par configuration du job.
- [ ] **F09** `config/topics.yaml` — Dictionnaire exécutable des topics et paramètres. (État initial : starter fourni). Critère : Deux exécutions de l’init ne recréent ni ne suppriment des topics.
- [ ] **F10** `config/rules-v1.json` — Politique de scoring de démonstration versionnée. (État initial : starter fourni). Critère : Un changement de politique nécessite nouvelle version et tests de fixtures.
- [ ] **F11** `.env.example` — Contrat de configuration locale sans secret réel. (État initial : starter fourni). Critère : Les noms des variables correspondent aux consommateurs ; .env ignoré.
- [ ] **F12** `.gitignore` — Hygiène Git. (État initial : starter fourni). Critère : Aucun secret ou binaire généré dans git status.

## Phase 02 — Infrastructure et base serving
- [ ] **F13** `infra/compose.yml` — Infrastructure core locale. (État initial : à implémenter). Critère : docker compose config valide ; core healthy ; persistance après restart.
- [ ] **F14** `infra/kafka/init_topics.py` — Provisionnement idempotent du broker. (État initial : à implémenter). Critère : Relance sans mutation destructive ; vérification de configuration.
- [ ] **F15** `infra/flink/flink-conf.yaml` — Paramètres communs JobManager/TaskManager. (État initial : à implémenter). Critère : Checkpoint terminé puis restart depuis checkpoint testé.
- [ ] **F16** `db/migrations/001_serving.sql` — Schéma de serving source de vérité métier des cas. (État initial : starter fourni). Critère : Migration vide réussit ; doublon refusé ; état cas versionné.
- [ ] **F17** `db/migrations/002_case_outbox.sql` — Extension publication asynchrone transitions analystes. (État initial : starter fourni). Critère : Crash après commit ne perd pas l’événement ; publication en doublon neutralisée.
- [ ] **F18** `Makefile` — Interface CLI développeur. (État initial : à implémenter). Critère : make help liste les cibles ; smoke échoue si dépendance indisponible.

## Phase 03 — Production synthétique
- [ ] **F19** `services/generator/pyproject.toml` — Packaging et dépendances du producteur. (État initial : à implémenter). Critère : Installation propre et commande --help.
- [ ] **F20** `services/generator/Dockerfile` — Image reproductible du générateur. (État initial : à implémenter). Critère : Image démarre et lit configuration injectée.
- [ ] **F21** `services/generator/src/fraudgen/__init__.py` — Racine du package Python. (État initial : à implémenter). Critère : Import fonctionne sans Kafka.
- [ ] **F22** `services/generator/src/fraudgen/settings.py` — Configuration typée du simulateur. (État initial : à implémenter). Critère : Variables invalides échouent avant production.
- [ ] **F23** `services/generator/src/fraudgen/models.py` — Modèle transaction synthétique et sérialisation. (État initial : à implémenter). Critère : Fixture JSON conforme au contrat ; aucun label dans transaction.
- [ ] **F24** `services/generator/src/fraudgen/scenarios.py` — Génération de transactions normales et scénarios étiquetés. (État initial : à implémenter). Critère : Deux runs même seed et start_time produisent mêmes événements métier.
- [ ] **F25** `services/generator/src/fraudgen/faults.py` — Injection contrôlée de défauts de données. (État initial : à implémenter). Critère : Le nombre de défauts injectés est mesurable et reproductible.
- [ ] **F26** `services/generator/src/fraudgen/producer.py` — Adaptateur Kafka du simulateur. (État initial : à implémenter). Critère : Les messages sont visibles, erreurs remontées, app termine sans silent drop.
- [ ] **F27** `services/generator/src/fraudgen/main.py` — Entrypoint CLI de génération. (État initial : à implémenter). Critère : 100 événements attendus + défauts quantifiés, exit nonzero si delivery error.

## Phase 04 — Streaming Flink
- [ ] **F28** `flink-jobs/pom.xml` — Build Maven du job streaming et du writer. (État initial : à implémenter). Critère : mvn test/package et smoke dans cluster validés avant livraison.
- [ ] **F29** `flink-jobs/src/main/java/com/fraudstream/config/JobConfig.java` — Configuration de job et validations de démarrage. (État initial : à implémenter). Critère : Config invalide refuse le lancement.
- [ ] **F30** `flink-jobs/src/main/java/com/fraudstream/model/RawRecord.java` — Envelope source durable. (État initial : à implémenter). Critère : Test de construction avec record invalide mais position connue.
- [ ] **F31** `flink-jobs/src/main/java/com/fraudstream/model/Transaction.java` — Modèle métier immuable de transaction validée. (État initial : à implémenter). Critère : Unités, UUID et égalité hash métier correctes.
- [ ] **F32** `flink-jobs/src/main/java/com/fraudstream/model/Features.java` — Features calculées sans regard vers le futur. (État initial : à implémenter). Critère : Cas hors ordre ne lit jamais un événement futur.
- [ ] **F33** `flink-jobs/src/main/java/com/fraudstream/model/Decision.java` — Objet résultat immutable. (État initial : à implémenter). Critère : Sérialisation valide et ID stable au replay.
- [ ] **F34** `flink-jobs/src/main/java/com/fraudstream/model/RejectedEvent.java` — Objet rejet ou retard. (État initial : à implémenter). Critère : Enveloppe valide même si parsing échoue.
- [ ] **F35** `flink-jobs/src/main/java/com/fraudstream/source/RawKafkaDeserializer.java` — Adaptation du ConsumerRecord Kafka en RawRecord. (État initial : à implémenter). Critère : Octets invalides atteignent validation et DLQ.
- [ ] **F36** `flink-jobs/src/main/java/com/fraudstream/operator/ValidateTransaction.java` — Validation et normalisation avant event-time. (État initial : à implémenter). Critère : Message malformé suivi d’un valide ne fait pas tomber le job.
- [ ] **F37** `flink-jobs/src/main/java/com/fraudstream/time/EventTimePolicy.java` — Stratégie watermark et classification des événements tardifs. (État initial : à implémenter). Critère : Partition inactive ne bloque pas indéfiniment les autres ; retards observés.
- [ ] **F38** `flink-jobs/src/main/java/com/fraudstream/state/AccountHistory.java` — Abstraction logique historique et calcul de features. (État initial : à implémenter). Critère : Comptes séparés, aucun futur, eviction correcte.
- [ ] **F39** `flink-jobs/src/main/java/com/fraudstream/rules/RuleSet.java` — Parser/validator de config de scoring. (État initial : à implémenter). Critère : Même features/config donnent même résultat.
- [ ] **F40** `flink-jobs/src/main/java/com/fraudstream/operator/AccountScoreFunction.java` — Opérateur stateful principal. (État initial : à implémenter). Critère : Doublon exact sans seconde décision ; conflit isolé ; out-of-order correctement traité.
- [ ] **F41** `flink-jobs/src/main/java/com/fraudstream/sink/KafkaSinks.java` — Factories des sinks scored/invalid/late. (État initial : à implémenter). Critère : Messages JSON conformes ; modes testés séparément et latence documentée.
- [ ] **F42** `flink-jobs/src/main/java/com/fraudstream/FraudStreamingJob.java` — Composition du DAG streaming et entrypoint. (État initial : à implémenter). Critère : Job démarre, traitement end-to-end et checkpoint visibles.
- [ ] **F43** `infra/flink/submit_job.sh` — Soumission contrôlée du jar. (État initial : à implémenter). Critère : Une exécution soumet le job ; relance n’engendre pas de doublon non contrôlé.

## Phase 05 — Projection idempotente
- [ ] **F44** `services/projector/pyproject.toml` — Packaging consumer transactions.scored. (État initial : à implémenter). Critère : Import/installation propre.
- [ ] **F45** `services/projector/Dockerfile` — Image projector. (État initial : à implémenter). Critère : Container lance consumer correctement.
- [ ] **F46** `services/projector/src/fraudprojector/__init__.py` — Racine package projector. (État initial : à implémenter). Critère : Aucun effet de bord.
- [ ] **F47** `services/projector/src/fraudprojector/settings.py` — Configuration du consumer et DB. (État initial : à implémenter). Critère : Mauvais DSN et topic absents rapportés explicitement.
- [ ] **F48** `services/projector/src/fraudprojector/repository.py` — Projection PostgreSQL idempotente. (État initial : à implémenter). Critère : Replay du même decision_id ne crée qu’une décision/cas ; crash SQL rollback.
- [ ] **F49** `services/projector/src/fraudprojector/consumer.py` — Boucle Kafka et commits d’offset. (État initial : à implémenter). Critère : Crash après DB commit avant offset commit = retry idempotent.
- [ ] **F50** `services/projector/src/fraudprojector/metrics.py` — Mesures techniques de projection. (État initial : à implémenter). Critère : Mesure jusqu’au commit et pas seulement score.
- [ ] **F51** `services/projector/src/fraudprojector/main.py` — Bootstrap consumer + signal handling. (État initial : à implémenter). Critère : Shutdown sans offset prématuré.

## Phase 06 — API et interface
- [ ] **F52** `services/api/pyproject.toml` — Packaging FastAPI. (État initial : à implémenter). Critère : Installation et import app réussis.
- [ ] **F53** `services/api/Dockerfile` — Image API de serving. (État initial : à implémenter). Critère : Container prêt après PG et migrations.
- [ ] **F54** `services/api/src/fraud_api/__init__.py` — Namespace Python de l’API. (État initial : à implémenter). Critère : Import isolé.
- [ ] **F55** `services/api/src/fraud_api/settings.py` — Configuration d’API. (État initial : à implémenter). Critère : Config invalide empêche readiness.
- [ ] **F56** `services/api/src/fraud_api/schemas.py` — Schémas HTTP request/response. (État initial : à implémenter). Critère : OpenAPI contient modèles cohérents et validation 422.
- [ ] **F57** `services/api/src/fraud_api/security.py` — Contrôle d’identité et rôle. (État initial : à implémenter). Critère : Accès anonyme interdit hors health et mode synthétique explicite.
- [ ] **F58** `services/api/src/fraud_api/repository.py` — Queries paginées et audit métier. (État initial : à implémenter). Critère : Concurrence double update → un 409 ; pas de SQL injection.
- [ ] **F59** `services/api/src/fraud_api/routes.py` — Routes métier et status HTTP. (État initial : à implémenter). Critère : Contrat HTTP testé pour happy path et erreur.
- [ ] **F60** `services/api/src/fraud_api/main.py` — Factory de FastAPI et health. (État initial : à implémenter). Critère : App testable avec repository fake et startup réel.
- [ ] **F61** `services/ui/pyproject.toml` — Packaging Streamlit. (État initial : à implémenter). Critère : Install et démarrage sans credentials PG.
- [ ] **F62** `services/ui/Dockerfile` — Image de restitution. (État initial : à implémenter). Critère : UI disponible lorsque API ready.
- [ ] **F63** `services/ui/app.py` — Dashboard analyste temps réel. (État initial : à implémenter). Critère : Une décision simulée apparaît, modification avec 409 visible.

## Phase 07 — Tests MVP
- [ ] **F64** `tests/fixtures/transactions.jsonl` — Cas d’essai reproductibles de flux. (État initial : à implémenter). Critère : Tests savent quelle décision/rejet est attendu.
- [ ] **F65** `flink-jobs/src/test/java/com/fraudstream/RuleSetTest.java` — Tests unitaires policy score. (État initial : à implémenter). Critère : JUnit passe sans cluster.
- [ ] **F66** `flink-jobs/src/test/java/com/fraudstream/AccountScoreFunctionTest.java` — Tests du state et du temps événementiel. (État initial : à implémenter). Critère : Toutes les sorties et état sont déterministes dans données de test.
- [ ] **F67** `tests/integration/test_projector.py` — Tests Kafka→PG et idempotence. (État initial : à implémenter). Critère : Une seule décision/cas, conflits persistés et offset sûr.
- [ ] **F68** `tests/integration/test_api.py` — Tests du contrat HTTP. (État initial : à implémenter). Critère : Aucune route métier sans auth ; réponses conformes.
- [ ] **F69** `tests/e2e/test_pipeline.py` — Validation système complet. (État initial : à implémenter). Critère : N valides distinctes → N décisions et rejets attendus.

## Phase 08 — Lakehouse
- [ ] **F70** `infra/compose.analytics.yml` — Extension Lakehouse et analytics. (État initial : à implémenter). Critère : Compose analytics démarre sans bloquer les décisions en ligne.
- [ ] **F71** `infra/minio/init_buckets.sh` — Provisionnement stockage objet. (État initial : à implémenter). Critère : Relance ne supprime aucune donnée.
- [ ] **F72** `infra/iceberg/catalog.yaml` — Configuration du service catalogue REST choisi. (État initial : à implémenter). Critère : Même table visible des deux moteurs.
- [ ] **F73** `infra/trino/catalog/iceberg.properties` — Catalogue Trino pour Iceberg. (État initial : à implémenter). Critère : SELECT sur table écrite par Flink réussit.
- [ ] **F74** `lakehouse/ddl/001_tables.sql` — DDL logique Bronze/Silver. (État initial : à implémenter). Critère : Trino lit toutes tables avec types et dates corrects.
- [ ] **F75** `flink-jobs/src/main/java/com/fraudstream/lake/LakeWriterJob.java` — Job d’archivage indépendant. (État initial : à implémenter). Critère : Writer restart réconcilié ; retard n’affecte pas serving.

## Phase 09 — Analytics & orchestration
- [ ] **F76** `analytics/dbt/dbt_project.yml` — Projet dbt analytique. (État initial : à implémenter). Critère : dbt parse et build sur tables démo.
- [ ] **F77** `analytics/dbt/profiles.yml.example` — Configuration connexion dbt/Trino. (État initial : à implémenter). Critère : Connexion dbt debug après infrastructure.
- [ ] **F78** `analytics/dbt/models/sources.yml` — Déclaration sources et freshness. (État initial : à implémenter). Critère : dbt source freshness retourne statut attendu.
- [ ] **F79** `analytics/dbt/models/staging/stg_decisions.sql` — Nettoyage observations de décision. (État initial : à implémenter). Critère : Schéma canonique stable et score borné.
- [ ] **F80** `analytics/dbt/models/intermediate/int_decisions_canonical.sql` — Dédoublonnage analytique et conflits. (État initial : à implémenter). Critère : N observations même ID/hash = 1 décision ; conflits exclus et comptés.
- [ ] **F81** `analytics/dbt/models/marts/fraud_hourly.sql` — KPIs par heure/canal. (État initial : à implémenter). Critère : Totaux match dataset de contrôle.
- [ ] **F82** `analytics/dbt/models/marts/rule_performance.sql` — Évaluation label as-of. (État initial : à implémenter). Critère : Valeurs vérifiées sur fixtures synthétiques annotées.
- [ ] **F83** `analytics/dbt/models/marts/data_quality_daily.sql` — Mesures DQ et réconciliation. (État initial : à implémenter). Critère : Bilan des défauts injectés cohérent avec journal de test.
- [ ] **F84** `analytics/dbt/models/schema.yml` — Tests de modèle et dictionnaire analytique. (État initial : à implémenter). Critère : dbt test échoue sur fixture dupliquée/conflictuelle.
- [ ] **F85** `orchestration/requirements.txt` — Dépendances image Airflow batch. (État initial : à implémenter). Critère : Installation reproductible et DAGs importables.
- [ ] **F86** `orchestration/dags/hourly_gold.py` — DAG batch dbt. (État initial : à implémenter). Critère : Relance même intervalle ne double pas KPIs.
- [ ] **F87** `orchestration/dags/daily_reconciliation.py` — Réconciliation Kafka/Lake/PG. (État initial : à implémenter). Critère : Écart injecté détecté avec cause documentée.
- [ ] **F88** `orchestration/dags/iceberg_maintenance.py` — Maintenance table format. (État initial : à implémenter). Critère : Exécution sur environnement de test préserve lecture récente.

## Phase 10 — Observabilité, CI & benchmark
- [ ] **F89** `infra/compose.observability.yml` — Stack métriques indépendante. (État initial : à implémenter). Critère : Dashboard lit métriques réelles et services core restent indépendants.
- [ ] **F90** `infra/prometheus/prometheus.yml` — Scrape targets et intervalles. (État initial : à implémenter). Critère : Targets up ; histogram quantiles calculables.
- [ ] **F91** `infra/prometheus/alerts.yml` — Règles d’alerte d’exploitation. (État initial : à implémenter). Critère : Injection de panne déclenche alerte et résolution visible.
- [ ] **F92** `infra/grafana/dashboards/fraudstream.json` — Dashboard technique versionné. (État initial : à implémenter). Critère : Dashboard importable, panels alimentés par Prometheus.
- [ ] **F93** `tests/load/benchmark.py` — Test de charge et rapport mesuré. (État initial : à implémenter). Critère : Rapport JSON/Markdown avec matériel, versions et SLO pass/fail.
- [ ] **F94** `tests/chaos/test_recovery.py` — Scénarios panne contrôlés. (État initial : à implémenter). Critère : Résumé des IDs attendus/observés, recovery time réel.
- [ ] **F95** `.github/workflows/ci.yml` — CI lint/build/test. (État initial : à implémenter). Critère : Un commit invalidant schéma ou code bloque pipeline.
- [ ] **F96** `docs/benchmark.md` — Template de rapport et limites. (État initial : à implémenter). Critère : Aucun chiffre de performance inventé.
- [ ] **F97** `services/projector/src/fraudprojector/outbox_publisher.py` — Option V3 : relay des changements de cas vers Kafka. (État initial : à implémenter). Critère : Crash publish-before-mark entraîne retry sans double effet aval.
