# F63 — services/ui/app.py

**Phase 06 : API et interface**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Dashboard analyste temps réel.

## Contrat : entrées, sorties et interface

API GET KPIs/decisions/cases, PATCH status via client.

## Implémentation attendue

Refresh cadencé, filtres, détail raisons/features/cas, présentation latence & lag ; gérer indisponibilité.

## Dépendances et fichiers liés

- **F59** — `services/api/src/fraud_api/routes.py`
- **F61** — `services/ui/pyproject.toml`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Une décision simulée apparaît, modification avec 409 visible.

## Livraison

Créer ou compléter le fichier cible `services/ui/app.py` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
