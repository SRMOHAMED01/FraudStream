# FraudStream — ordre de développement et jalons

## Stratégie

Construire une tranche verticale avec des données synthétiques et tester à chaque frontière. Les numéros des phases sont des regroupements architecturaux ; les fichiers de test peuvent être implémentés en même temps que le composant testé. Pas besoin d'Iceberg, Airflow, dbt ou Kafka transactions pour la première démo.

| Jalon | Fichiers / tickets | Travail | Critère de sortie |
|---|---|---|---|
| M0 : fondations | F01–F12, F16 | Contrats, règles toy, ADR, config, DDL ; valider JSON exemples et décider versions | Schémas validés, décision versionnée, contrat source stable |
| M1 : infrastructure | F13–F15, F18 | Compose minimal Kafka/PostgreSQL/Flink ; init topics et migration avant applications | Broker et DB healthy, write/read message simple, checkpoint path prêt |
| M2 : ingestion | F19–F27, F64 | Générer un dataset seedé et produire raw/labels, injecter défauts | Reproductibilité et volumes attendus ; labels indépendants |
| M3 : streaming | F28–F43, F65–F66 | Parser, valider, attribuer event-time, état, score et sinks Kafka | Décisions/rejets visibles ; score déterministe et tests time/state |
| M4 : serving | F44–F51, F67 | Consommateur idempotent, transaction PG puis commit offset | Rejouter le même ensemble → aucune ligne décision/cas supplémentaire |
| M5 : restitution | F52–F63, F68–F69 | API, auth démo explicite et dashboard Streamlit | Démo E2E et cas analyste ; auth et pagination correctes |
| M6 : fiabilité | F04, F94, F15, F42, F49 | Test de panne worker et DB, replay et rapport | Absence perte logique après reprise dans scénario testé ; résultat mesuré |
| M7 : historique | F70–F75 | Profil analytics : MinIO, catalogue Iceberg, lake writer, Trino | Lire raw, décisions, rejets ; reprise du writer sans bloquer hot path |
| M8 : qualité/BI | F76–F88 | dbt, KPIs/labels, qualité, Airflow batch, réconciliation | Rejouer un intervalle sans double KPIs ; divergences expliquées |
| M9 : exploitation | F89–F96, F17/F97 option | Metrics, alerts, CI, load tests, mode Flink transactional, outbox optionnel | Mesures réelles p95/p99, débit et reprise ; comparaison modes |
 
### Demandes de code à créer en premier

- Ticket F05 → contrat de transaction validée ; F06 → décision, F07 → rejet et F08 → labels.
- F13 → compose de broker/DB/jobmanager/taskmanager ; les services non implémentés ne doivent pas être démarrés avant leur build.
- F27 → produire N événements validés et compter envoi/erreur.
- F42 → job Flink. Développer F36 et F39 unit tests avant F40 stateful.
- F48 → transaction idempotente. Portée unique transaction identity + version de décision.
- F60 → API. Tester HTTP avec fakes puis PG.
- F69 → premier E2E vert avant lakehouse.

## Branches et commits suggérés

1. feat/contracts-and-infra
2. feat/synthetic-generator
3. feat/flink-validation-score
4. feat/postgres-projector
5. feat/serving-api-ui
6. test/recovery-and-replay
7. feat/iceberg-analytics
8. feat/observability-benchmark

Chaque PR a un objectif, un test automatique et un runbook ou ADR si modification de garantie.

## Critères MVP

- Données exclusivement fictives.
- 100 transactions valides distinctes attendues → 100 décisions après stabilisation (test avec timestamps maîtrisés).
- Invalides et retards explicitement comptabilisés.
- Un doublon exact → une décision durable.
- Un conflit UUID/contenu → incident, original inchangé.
- Une intervention analyste versionnée et auditée.
- Une API et UI fonctionnelles sans accès DB direct depuis UI.
- Mesurer la latence producteur→commit PG et les erreurs ; ne revendiquer aucun SLA avant mesure.

## Extensions volontairement différées

Outbox de cas, Schema Registry sur flux normalisés, modèle ML offline, multi-broker, déploiement Kubernetes, Redis et exactly-once Kafka. Ne pas livrer des services supplémentaires sans besoin mesuré. Le dossier décrit une architecture projet portfolio, pas une autorisation de paiement bancaire réelle.
