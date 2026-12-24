# F68 — tests/integration/test_api.py

**Phase 07 : Tests MVP**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Tests du contrat HTTP.

## Contrat : entrées, sorties et interface

FastAPI TestClient + DB test, principal fake contrôlé.

## Implémentation attendue

GET paginé, statut de cas, 401/403, 409, 503.

## Dépendances et fichiers liés

- **F59** — `services/api/src/fraud_api/routes.py`
- **F60** — `services/api/src/fraud_api/main.py`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Aucune route métier sans auth ; réponses conformes.

## Livraison

Créer ou compléter le fichier cible `tests/integration/test_api.py` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
