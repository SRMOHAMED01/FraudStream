# F84 — analytics/dbt/models/schema.yml

**Phase 09 : Analytics & orchestration**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Tests de modèle et dictionnaire analytique.

## Contrat : entrées, sorties et interface

Tests not_null/unique/accepted_values, relationships pertinentes et descriptions grains.

## Implémentation attendue

Tester canonical ID unique, actions, score ; singular test pour conflits non comptés.

## Dépendances et fichiers liés

- **F80** — `analytics/dbt/models/intermediate/int_decisions_canonical.sql`
- **F81** — `analytics/dbt/models/marts/fraud_hourly.sql`
- **F82** — `analytics/dbt/models/marts/rule_performance.sql`
- **F83** — `analytics/dbt/models/marts/data_quality_daily.sql`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

dbt test échoue sur fixture dupliquée/conflictuelle.

## Livraison

Créer ou compléter le fichier cible `analytics/dbt/models/schema.yml` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
