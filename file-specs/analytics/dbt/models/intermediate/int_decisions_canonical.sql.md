# F80 — analytics/dbt/models/intermediate/int_decisions_canonical.sql

**Phase 09 : Analytics & orchestration**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Dédoublonnage analytique et conflits.

## Contrat : entrées, sorties et interface

one row/decision_id avec hash métier ; conflict flag et first observed.

## Implémentation attendue

Dédupliquer observations exactes ; isoler hash divergents avant KPIs ; vue/rebuild partition MVP.

## Dépendances et fichiers liés

- **F79** — `analytics/dbt/models/staging/stg_decisions.sql`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

N observations même ID/hash = 1 décision ; conflits exclus et comptés.

## Livraison

Créer ou compléter le fichier cible `analytics/dbt/models/intermediate/int_decisions_canonical.sql` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
