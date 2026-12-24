# F67 — tests/integration/test_projector.py

**Phase 07 : Tests MVP**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Tests Kafka→PG et idempotence.

## Contrat : entrées, sorties et interface

Fixture DB/migration, scored message et processus projector.

## Implémentation attendue

Replay, hash mismatch, failure database, crash après commit ; assertions SQL.

## Dépendances et fichiers liés

- **F48** — `services/projector/src/fraudprojector/repository.py`
- **F49** — `services/projector/src/fraudprojector/consumer.py`
- **F64** — `tests/fixtures/transactions.jsonl`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Une seule décision/cas, conflits persistés et offset sûr.

## Livraison

Créer ou compléter le fichier cible `tests/integration/test_projector.py` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
