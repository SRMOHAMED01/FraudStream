# F55 — services/api/src/fraud_api/settings.py

**Phase 06 : API et interface**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Configuration d’API.

## Contrat : entrées, sorties et interface

Settings: DSN, page_limit, auth_mode, timeout, log level.

## Implémentation attendue

Validation startup ; secret JWT fourni hors Git ; auth démo clairement limitée.

## Dépendances et fichiers liés

- **F11** — `.env.example`
- **F52** — `services/api/pyproject.toml`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Config invalide empêche readiness.

## Livraison

Créer ou compléter le fichier cible `services/api/src/fraud_api/settings.py` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
