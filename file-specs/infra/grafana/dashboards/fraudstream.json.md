# F92 — infra/grafana/dashboards/fraudstream.json

**Phase 10 : Observabilité, CI & benchmark**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Dashboard technique versionné.

## Contrat : entrées, sorties et interface

Débit, p50/p95/p99 E2E, lag, rejets, checkpoint duration/failures.

## Implémentation attendue

Variables environment, unités claires et fenêtre ; aucun chiffre hardcodé comme résultat.

## Dépendances et fichiers liés

- **F90** — `infra/prometheus/prometheus.yml`
- **F91** — `infra/prometheus/alerts.yml`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Dashboard importable, panels alimentés par Prometheus.

## Livraison

Créer ou compléter le fichier cible `infra/grafana/dashboards/fraudstream.json` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
