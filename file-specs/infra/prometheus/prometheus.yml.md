# F90 — infra/prometheus/prometheus.yml

**Phase 10 : Observabilité, CI & benchmark**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Scrape targets et intervalles.

## Contrat : entrées, sorties et interface

Flink reporter, projector, API si instrumentée, exporters ; labels service/environment.

## Implémentation attendue

Intervals adaptés, no high-cardinality IDs ; alert configuration.

## Dépendances et fichiers liés

- **F15** — `infra/flink/flink-conf.yaml`
- **F50** — `services/projector/src/fraudprojector/metrics.py`
- **F89** — `infra/compose.observability.yml`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Targets up ; histogram quantiles calculables.

## Livraison

Créer ou compléter le fichier cible `infra/prometheus/prometheus.yml` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
