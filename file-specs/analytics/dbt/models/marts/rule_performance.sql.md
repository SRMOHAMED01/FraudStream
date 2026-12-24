# F82 — analytics/dbt/models/marts/rule_performance.sql

**Phase 09 : Analytics & orchestration**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Évaluation label as-of.

## Contrat : entrées, sorties et interface

Jointure décision ↔ label disponible à date d’évaluation ; TP/FP/FN/TN, precision/recall.

## Implémentation attendue

Pas de leakage ; métriques nulles si dénominateur zéro ; reporting par version.

## Dépendances et fichiers liés

- **F08** — `contracts/label.schema.json`
- **F80** — `analytics/dbt/models/intermediate/int_decisions_canonical.sql`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Valeurs vérifiées sur fixtures synthétiques annotées.

## Livraison

Créer ou compléter le fichier cible `analytics/dbt/models/marts/rule_performance.sql` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
