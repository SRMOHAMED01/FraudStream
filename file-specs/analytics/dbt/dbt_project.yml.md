# F76 — analytics/dbt/dbt_project.yml

**Phase 09 : Analytics & orchestration**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Projet dbt analytique.

## Contrat : entrées, sorties et interface

Models staging/intermediate/marts, tests, docs.

## Implémentation attendue

Sélection phases, conventions noms/partitions ; profile Trino séparé.

## Dépendances et fichiers liés

- **F73** — `infra/trino/catalog/iceberg.properties`
- **F74** — `lakehouse/ddl/001_tables.sql`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

dbt parse et build sur tables démo.

## Livraison

Créer ou compléter le fichier cible `analytics/dbt/dbt_project.yml` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
