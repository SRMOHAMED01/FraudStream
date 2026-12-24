# F02 — docs/architecture.md

**Phase 01 : Contrats et décisions**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Architecture logique, physique et frontières de responsabilité.

## Contrat : entrées, sorties et interface

C4 context/container, topic map, flux hot path et batch, modèle des données.

## Implémentation attendue

Préciser les unités MAD en centimes, PostgreSQL comme serving, Kafka comme journal temporaire, Iceberg comme archive analytique ; pas de transaction distribuée.

## Dépendances et fichiers liés

- **F05** — `contracts/transaction.schema.json`
- **F06** — `contracts/decision.schema.json`
- **F07** — `contracts/rejected-event.schema.json`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Le schéma identifie chaque service, topic, base et sens des flux.

## Livraison

Créer ou compléter le fichier cible `docs/architecture.md` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
