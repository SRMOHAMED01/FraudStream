# F78 — analytics/dbt/models/sources.yml

**Phase 09 : Analytics & orchestration**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Déclaration sources et freshness.

## Contrat : entrées, sorties et interface

Iceberg Bronze/Silver, loaded_at_field si pertinent, tests clés.

## Implémentation attendue

Documenter grains, nullable et timestamps ; freshness ne remplace pas reconciliation.

## Dépendances et fichiers liés

- **F74** — `lakehouse/ddl/001_tables.sql`
- **F76** — `analytics/dbt/dbt_project.yml`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

dbt source freshness retourne statut attendu.

## Livraison

Créer ou compléter le fichier cible `analytics/dbt/models/sources.yml` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
