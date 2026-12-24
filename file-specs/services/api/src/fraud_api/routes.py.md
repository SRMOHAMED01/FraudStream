# F59 — services/api/src/fraud_api/routes.py

**Phase 06 : API et interface**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Routes métier et status HTTP.

## Contrat : entrées, sorties et interface

GET /v1/decisions, /cases, /kpis; PATCH /v1/cases/{id}.

## Implémentation attendue

Auth obligatoire, cursor opaque, 404/409/422/503, réponse typée.

## Dépendances et fichiers liés

- **F56** — `services/api/src/fraud_api/schemas.py`
- **F57** — `services/api/src/fraud_api/security.py`
- **F58** — `services/api/src/fraud_api/repository.py`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Contrat HTTP testé pour happy path et erreur.

## Livraison

Créer ou compléter le fichier cible `services/api/src/fraud_api/routes.py` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
