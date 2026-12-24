# F61 — services/ui/pyproject.toml

**Phase 06 : API et interface**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Packaging Streamlit.

## Contrat : entrées, sorties et interface

streamlit, httpx, pandas ; version pin et commande streamlit run.

## Implémentation attendue

UI consomme API, pas PG.

## Dépendances et fichiers liés

- **F59** — `services/api/src/fraud_api/routes.py`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Install et démarrage sans credentials PG.

## Livraison

Créer ou compléter le fichier cible `services/ui/pyproject.toml` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
