# F53 — services/api/Dockerfile

**Phase 06 : API et interface**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Image API de serving.

## Contrat : entrées, sorties et interface

Base pin, compte non-root, app et migrations externes.

## Implémentation attendue

Ne pas embarquer secrets, limiter ports ; healthcheck /health/ready.

## Dépendances et fichiers liés

- **F52** — `services/api/pyproject.toml`
- **F13** — `infra/compose.yml`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Container prêt après PG et migrations.

## Livraison

Créer ou compléter le fichier cible `services/api/Dockerfile` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
