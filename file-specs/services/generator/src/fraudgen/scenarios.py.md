# F24 — services/generator/src/fraudgen/scenarios.py

**Phase 03 : Production synthétique**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Génération de transactions normales et scénarios étiquetés.

## Contrat : entrées, sorties et interface

generate(seed, count, start_time) → Iterator[ScenarioRecord(transaction,label)].

## Implémentation attendue

Distribuer comptes, commerçants et canaux fictifs ; labels indépendants, exemples difficiles ; enregistrer seed.

## Dépendances et fichiers liés

- **F23** — `services/generator/src/fraudgen/models.py`
- **F08** — `contracts/label.schema.json`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Deux runs même seed et start_time produisent mêmes événements métier.

## Livraison

Créer ou compléter le fichier cible `services/generator/src/fraudgen/scenarios.py` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
