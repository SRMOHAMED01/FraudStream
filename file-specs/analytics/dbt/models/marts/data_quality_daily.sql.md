# F83 — analytics/dbt/models/marts/data_quality_daily.sql

**Phase 09 : Analytics & orchestration**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Mesures DQ et réconciliation.

## Contrat : entrées, sorties et interface

grain jour × topic ; invalid, late, conflicts, duplicates, lag/unknown.

## Implémentation attendue

Différencier rejets des transactions valides ; positions Kafka distinctes ; volumes incomplets signalés.

## Dépendances et fichiers liés

- **F74** — `lakehouse/ddl/001_tables.sql`
- **F80** — `analytics/dbt/models/intermediate/int_decisions_canonical.sql`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Bilan des défauts injectés cohérent avec journal de test.

## Livraison

Créer ou compléter le fichier cible `analytics/dbt/models/marts/data_quality_daily.sql` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
