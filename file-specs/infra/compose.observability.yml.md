# F89 — infra/compose.observability.yml

**Phase 10 : Observabilité, CI & benchmark**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Stack métriques indépendante.

## Contrat : entrées, sorties et interface

Prometheus, Grafana, exporters, réseau commun ; pas d’accès public par défaut.

## Implémentation attendue

Volumes dashboards, configurations provisionnées ; health et secrets.

## Dépendances et fichiers liés

- **F13** — `infra/compose.yml`
- **F50** — `services/projector/src/fraudprojector/metrics.py`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Dashboard lit métriques réelles et services core restent indépendants.

## Livraison

Créer ou compléter le fichier cible `infra/compose.observability.yml` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
