# F23 — services/generator/src/fraudgen/models.py

**Phase 03 : Production synthétique**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Modèle transaction synthétique et sérialisation.

## Contrat : entrées, sorties et interface

Transaction dataclass, to_payload(); label séparé.

## Implémentation attendue

Montants entiers, UTC ISO, UUID stables à partir du seed lorsque déterminisme demandé.

## Dépendances et fichiers liés

- **F05** — `contracts/transaction.schema.json`
- **F08** — `contracts/label.schema.json`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Fixture JSON conforme au contrat ; aucun label dans transaction.

## Livraison

Créer ou compléter le fichier cible `services/generator/src/fraudgen/models.py` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
