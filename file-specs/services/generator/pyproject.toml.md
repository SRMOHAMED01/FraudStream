# F19 — services/generator/pyproject.toml

**Phase 03 : Production synthétique**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Packaging et dépendances du producteur.

## Contrat : entrées, sorties et interface

Python, confluent-kafka, Faker, jsonschema, CLI fraudgen.

## Implémentation attendue

Versions verrouillées après test ; entrypoint vers fraudgen.main:main.

## Dépendances et fichiers liés

- **F05** — `contracts/transaction.schema.json`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Installation propre et commande --help.

## Livraison

Créer ou compléter le fichier cible `services/generator/pyproject.toml` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
