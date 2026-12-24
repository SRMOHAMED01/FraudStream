# F56 — services/api/src/fraud_api/schemas.py

**Phase 06 : API et interface**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Schémas HTTP request/response.

## Contrat : entrées, sorties et interface

DecisionView, CaseView, CasePatch(expected_version,status,assignee), Page, KpiWindow.

## Implémentation attendue

Types et pagination bornés ; pas de champs réservés/PII.

## Dépendances et fichiers liés

- **F06** — `contracts/decision.schema.json`
- **F16** — `db/migrations/001_serving.sql`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

OpenAPI contient modèles cohérents et validation 422.

## Livraison

Créer ou compléter le fichier cible `services/api/src/fraud_api/schemas.py` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
