# F81 — analytics/dbt/models/marts/fraud_hourly.sql

**Phase 09 : Analytics & orchestration**  
**État : à implémenter** · FraudStream

## Responsabilité unique

KPIs par heure/canal.

## Contrat : entrées, sorties et interface

grain event_hour × channel × rules_version ; tx_count, review_count, flag_count, avg_score.

## Implémentation attendue

Calculer dénominateur et UTC ; différencier score et fraude confirmée.

## Dépendances et fichiers liés

- **F80** — `analytics/dbt/models/intermediate/int_decisions_canonical.sql`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Totaux match dataset de contrôle.

## Livraison

Créer ou compléter le fichier cible `analytics/dbt/models/marts/fraud_hourly.sql` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
