# F60 — services/api/src/fraud_api/main.py

**Phase 06 : API et interface**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Factory de FastAPI et health.

## Contrat : entrées, sorties et interface

create_app(settings), /health/live, /health/ready.

## Implémentation attendue

Lifespan pool, router, error mapping ; readiness test dépendances critiques.

## Dépendances et fichiers liés

- **F55** — `services/api/src/fraud_api/settings.py`
- **F59** — `services/api/src/fraud_api/routes.py`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

App testable avec repository fake et startup réel.

## Livraison

Créer ou compléter le fichier cible `services/api/src/fraud_api/main.py` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
