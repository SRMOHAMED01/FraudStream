# F58 — services/api/src/fraud_api/repository.py

**Phase 06 : API et interface**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Queries paginées et audit métier.

## Contrat : entrées, sorties et interface

list_decisions(cursor,filters), get_decision(id), list_cases, transition_case(expected_version), kpis(window).

## Implémentation attendue

SQL paramétré ; keyset(event_time,id) ; optimistic concurrency et case_audit dans transaction.

## Dépendances et fichiers liés

- **F16** — `db/migrations/001_serving.sql`
- **F17** — `db/migrations/002_case_outbox.sql`
- **F55** — `services/api/src/fraud_api/settings.py`
- **F56** — `services/api/src/fraud_api/schemas.py`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Concurrence double update → un 409 ; pas de SQL injection.

## Livraison

Créer ou compléter le fichier cible `services/api/src/fraud_api/repository.py` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
