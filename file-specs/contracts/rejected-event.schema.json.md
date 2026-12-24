# F07 — contracts/rejected-event.schema.json

**Phase 01 : Contrats et décisions**  
**État : starter fourni** · FraudStream

## Responsabilité unique

Contrat commun DLQ et late topic.

## Contrat : entrées, sorties et interface

source_topic, partition, offset, error_code, reason, observed_at, payload_ref ou bytes protégés.

## Implémentation attendue

Éviter les données sensibles dans les logs ; inclure watermark si late et trace du schéma ; pas de drop silencieux.

## Dépendances et fichiers liés

- **F05** — `contracts/transaction.schema.json`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Un rejet est traçable jusqu’à la source et rejouable selon runbook.

## Livraison

Créer ou compléter le fichier cible `contracts/rejected-event.schema.json` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
