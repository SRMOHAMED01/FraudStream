# F45 — services/projector/Dockerfile

**Phase 05 : Projection idempotente**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Image projector.

## Contrat : entrées, sorties et interface

Runtime Python pin, contrats, package, user non-root.

## Implémentation attendue

Pas de secrets incorporés, health command, signal de fermeture.

## Dépendances et fichiers liés

- **F44** — `services/projector/pyproject.toml`
- **F11** — `.env.example`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Container lance consumer correctement.

## Livraison

Créer ou compléter le fichier cible `services/projector/Dockerfile` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
