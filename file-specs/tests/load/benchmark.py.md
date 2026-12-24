# F93 — tests/load/benchmark.py

**Phase 10 : Observabilité, CI & benchmark**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Test de charge et rapport mesuré.

## Contrat : entrées, sorties et interface

run(rate=100/500, duration), mesurer produced→persisted et throughput, system metrics.

## Implémentation attendue

Warmup puis steady state ; charger labels séparément ; capturer erreurs et percentiles.

## Dépendances et fichiers liés

- **F27** — `services/generator/src/fraudgen/main.py`
- **F50** — `services/projector/src/fraudprojector/metrics.py`
- **F69** — `tests/e2e/test_pipeline.py`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Rapport JSON/Markdown avec matériel, versions et SLO pass/fail.

## Livraison

Créer ou compléter le fichier cible `tests/load/benchmark.py` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
