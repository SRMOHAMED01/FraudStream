# F64 — tests/fixtures/transactions.jsonl

**Phase 07 : Tests MVP**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Cas d’essai reproductibles de flux.

## Contrat : entrées, sorties et interface

Valides, doublons exacts, conflit, out-of-order, late en séquence annotée séparée.

## Implémentation attendue

Horodatages et IDs stables ; injecteur crée malformation brute hors JSONL.

## Dépendances et fichiers liés

- **F05** — `contracts/transaction.schema.json`
- **F07** — `contracts/rejected-event.schema.json`
- **F08** — `contracts/label.schema.json`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Tests savent quelle décision/rejet est attendu.

## Livraison

Créer ou compléter le fichier cible `tests/fixtures/transactions.jsonl` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
