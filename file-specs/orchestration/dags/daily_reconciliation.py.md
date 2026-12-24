# F87 — orchestration/dags/daily_reconciliation.py

**Phase 09 : Analytics & orchestration**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Réconciliation Kafka/Lake/PG.

## Contrat : entrées, sorties et interface

Lire manifest positions, canonical decisions et PG IDs ; écrire rapport par jour.

## Implémentation attendue

Expliquer missing, DLQ, late, duplicate, backlog ; ne pas rescorer online silencieusement.

## Dépendances et fichiers liés

- **F48** — `services/projector/src/fraudprojector/repository.py`
- **F74** — `lakehouse/ddl/001_tables.sql`
- **F80** — `analytics/dbt/models/intermediate/int_decisions_canonical.sql`
- **F85** — `orchestration/requirements.txt`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Écart injecté détecté avec cause documentée.

## Livraison

Créer ou compléter le fichier cible `orchestration/dags/daily_reconciliation.py` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
