# F52 — services/api/pyproject.toml

**Phase 06 : API et interface**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Packaging FastAPI.

## Contrat : entrées, sorties et interface

fastapi, pydantic, psycopg/pool, uvicorn, pytest, httpx.

## Implémentation attendue

Dépendances bornées/lock ; entrypoint uvicorn.

## Dépendances et fichiers liés

- **F16** — `db/migrations/001_serving.sql`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Installation et import app réussis.

## Livraison

Créer ou compléter le fichier cible `services/api/pyproject.toml` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
