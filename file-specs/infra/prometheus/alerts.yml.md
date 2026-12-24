# F91 — infra/prometheus/alerts.yml

**Phase 10 : Observabilité, CI & benchmark**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Règles d’alerte d’exploitation.

## Contrat : entrées, sorties et interface

Checkpoint fail, lag durable, projection conflicts, elevated latency, service down.

## Implémentation attendue

Seuils lab configurables, fenêtres for, annotations runbook ; métriques manquantes traitées.

## Dépendances et fichiers liés

- **F04** — `docs/runbook.md`
- **F90** — `infra/prometheus/prometheus.yml`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Injection de panne déclenche alerte et résolution visible.

## Livraison

Créer ou compléter le fichier cible `infra/prometheus/alerts.yml` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
