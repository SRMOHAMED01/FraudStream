# F50 — services/projector/src/fraudprojector/metrics.py

**Phase 05 : Projection idempotente**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Mesures techniques de projection.

## Contrat : entrées, sorties et interface

record_commit(produced_at, scored_at, now), counters, lag observation.

## Implémentation attendue

Histograms latence E2E, conflicts, db errors ; labels basse cardinalité.

## Dépendances et fichiers liés

- **F48** — `services/projector/src/fraudprojector/repository.py`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Mesure jusqu’au commit et pas seulement score.

## Livraison

Créer ou compléter le fichier cible `services/projector/src/fraudprojector/metrics.py` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
