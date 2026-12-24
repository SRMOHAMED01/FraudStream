# F57 — services/api/src/fraud_api/security.py

**Phase 06 : API et interface**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Contrôle d’identité et rôle.

## Contrat : entrées, sorties et interface

current_principal(token); require_role(analyst/engineer).

## Implémentation attendue

Vérifier signature, expiration et audience avec provider choisi ; pas de confiance en headers client.

## Dépendances et fichiers liés

- **F55** — `services/api/src/fraud_api/settings.py`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Accès anonyme interdit hors health et mode synthétique explicite.

## Livraison

Créer ou compléter le fichier cible `services/api/src/fraud_api/security.py` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
