# F86 — orchestration/dags/hourly_gold.py

**Phase 09 : Analytics & orchestration**  
**État : à implémenter** · FraudStream

## Responsabilité unique

DAG batch dbt.

## Contrat : entrées, sorties et interface

schedule horaire, dag run partition UTC → dbt build → qualité.

## Implémentation attendue

Tâches idempotentes, intervalle logique data_interval, retries bornés ; pas de hot path.

## Dépendances et fichiers liés

- **F81** — `analytics/dbt/models/marts/fraud_hourly.sql`
- **F82** — `analytics/dbt/models/marts/rule_performance.sql`
- **F83** — `analytics/dbt/models/marts/data_quality_daily.sql`
- **F84** — `analytics/dbt/models/schema.yml`
- **F85** — `orchestration/requirements.txt`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Relance même intervalle ne double pas KPIs.

## Livraison

Créer ou compléter le fichier cible `orchestration/dags/hourly_gold.py` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
