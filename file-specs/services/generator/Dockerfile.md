# F20 — services/generator/Dockerfile

**Phase 03 : Production synthétique**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Image reproductible du générateur.

## Contrat : entrées, sorties et interface

Base Python pin, install projet, copie contracts/config, compte non-root.

## Implémentation attendue

Pas de secrets au build ; entrypoint CLI et signal shutdown propre.

## Dépendances et fichiers liés

- **F19** — `services/generator/pyproject.toml`
- **F11** — `.env.example`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Image démarre et lit configuration injectée.

## Livraison

Créer ou compléter le fichier cible `services/generator/Dockerfile` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
