# F44 — services/projector/pyproject.toml

**Phase 05 : Projection idempotente**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Packaging consumer transactions.scored.

## Contrat : entrées, sorties et interface

Python, Kafka client, psycopg, jsonschema, prometheus-client.

## Implémentation attendue

Entry point fraudprojector.main ; verrouiller dépendances.

## Dépendances et fichiers liés

- **F06** — `contracts/decision.schema.json`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Import/installation propre.

## Livraison

Créer ou compléter le fichier cible `services/projector/pyproject.toml` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
