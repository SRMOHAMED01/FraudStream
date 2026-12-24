# F62 — services/ui/Dockerfile

**Phase 06 : API et interface**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Image de restitution.

## Contrat : entrées, sorties et interface

App Streamlit, non-root, endpoint API injecté.

## Implémentation attendue

Port local, health, pas de secrets DB.

## Dépendances et fichiers liés

- **F61** — `services/ui/pyproject.toml`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

UI disponible lorsque API ready.

## Livraison

Créer ou compléter le fichier cible `services/ui/Dockerfile` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
