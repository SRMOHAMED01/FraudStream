# F51 — services/projector/src/fraudprojector/main.py

**Phase 05 : Projection idempotente**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Bootstrap consumer + signal handling.

## Contrat : entrées, sorties et interface

main(); composer settings/repository/consumer/metrics.

## Implémentation attendue

Gérer SIGTERM, close propre après dernier offset sûr ; readiness vraie si DB et Kafka disponibles.

## Dépendances et fichiers liés

- **F47** — `services/projector/src/fraudprojector/settings.py`
- **F48** — `services/projector/src/fraudprojector/repository.py`
- **F49** — `services/projector/src/fraudprojector/consumer.py`
- **F50** — `services/projector/src/fraudprojector/metrics.py`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Shutdown sans offset prématuré.

## Livraison

Créer ou compléter le fichier cible `services/projector/src/fraudprojector/main.py` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
