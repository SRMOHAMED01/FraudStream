# F94 — tests/chaos/test_recovery.py

**Phase 10 : Observabilité, CI & benchmark**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Scénarios panne contrôlés.

## Contrat : entrées, sorties et interface

Kill/restart TaskManager, stopper PG, stopper consumer post-commit, restaurer.

## Implémentation attendue

Vérifier backlog, replay/restore, absence de perte logique après stabilisation ; nettoyage fixture.

## Dépendances et fichiers liés

- **F04** — `docs/runbook.md`
- **F42** — `flink-jobs/src/main/java/com/fraudstream/FraudStreamingJob.java`
- **F67** — `tests/integration/test_projector.py`
- **F69** — `tests/e2e/test_pipeline.py`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Résumé des IDs attendus/observés, recovery time réel.

## Livraison

Créer ou compléter le fichier cible `tests/chaos/test_recovery.py` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
