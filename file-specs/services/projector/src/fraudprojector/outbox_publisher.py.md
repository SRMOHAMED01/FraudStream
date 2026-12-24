# F97 — services/projector/src/fraudprojector/outbox_publisher.py

**Phase 10 : Observabilité, CI & benchmark**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Option V3 : relay des changements de cas vers Kafka.

## Contrat : entrées, sorties et interface

publish_pending(limit) → report ; table outbox et topic fraud.cases.events.v1.

## Implémentation attendue

Claim avec lease, publier ID stable, marquer après ack ; consommateur aval idempotent ; cette option ne bloque pas la politique de cas MVP.

## Dépendances et fichiers liés

- **F09** — `config/topics.yaml`
- **F17** — `db/migrations/002_case_outbox.sql`
- **F47** — `services/projector/src/fraudprojector/settings.py`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Crash publish-before-mark entraîne retry sans double effet aval.

## Livraison

Créer ou compléter le fichier cible `services/projector/src/fraudprojector/outbox_publisher.py` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
