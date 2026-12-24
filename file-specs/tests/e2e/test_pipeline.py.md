# F69 — tests/e2e/test_pipeline.py

**Phase 07 : Tests MVP**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Validation système complet.

## Contrat : entrées, sorties et interface

Générateur → Kafka → Flink → projector → API ; attendre condition bornée.

## Implémentation attendue

Injecter run_id de test, comparer transactions valides et rejets ; ne pas sleep arbitraire.

## Dépendances et fichiers liés

- **F27** — `services/generator/src/fraudgen/main.py`
- **F42** — `flink-jobs/src/main/java/com/fraudstream/FraudStreamingJob.java`
- **F51** — `services/projector/src/fraudprojector/main.py`
- **F60** — `services/api/src/fraud_api/main.py`
- **F64** — `tests/fixtures/transactions.jsonl`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

N valides distinctes → N décisions et rejets attendus.

## Livraison

Créer ou compléter le fichier cible `tests/e2e/test_pipeline.py` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
