# F79 — analytics/dbt/models/staging/stg_decisions.sql

**Phase 09 : Analytics & orchestration**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Nettoyage observations de décision.

## Contrat : entrées, sorties et interface

SELECT des scored_observations ; cast states, event day, versions, source positions.

## Implémentation attendue

Garder brut immutable, signaler valeurs invalides ; aucune écrasement de hash différent.

## Dépendances et fichiers liés

- **F74** — `lakehouse/ddl/001_tables.sql`
- **F78** — `analytics/dbt/models/sources.yml`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Schéma canonique stable et score borné.

## Livraison

Créer ou compléter le fichier cible `analytics/dbt/models/staging/stg_decisions.sql` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
