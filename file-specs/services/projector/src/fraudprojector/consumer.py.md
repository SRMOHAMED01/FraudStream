# F49 — services/projector/src/fraudprojector/consumer.py

**Phase 05 : Projection idempotente**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Boucle Kafka et commits d’offset.

## Contrat : entrées, sorties et interface

run(consumer, repository); process(message).

## Implémentation attendue

Valider contrat ; commit offset après DB commit ou traitement erreur durable explicite ; retries/backoff et pause partition ; jamais acquitter un write échoué.

## Dépendances et fichiers liés

- **F06** — `contracts/decision.schema.json`
- **F47** — `services/projector/src/fraudprojector/settings.py`
- **F48** — `services/projector/src/fraudprojector/repository.py`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Crash après DB commit avant offset commit = retry idempotent.

## Livraison

Créer ou compléter le fichier cible `services/projector/src/fraudprojector/consumer.py` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
