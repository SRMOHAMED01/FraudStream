# F85 — orchestration/requirements.txt

**Phase 09 : Analytics & orchestration**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Dépendances image Airflow batch.

## Contrat : entrées, sorties et interface

Adapter dbt/Trino et DB client, contraintes compatibles Airflow ; pin après test.

## Implémentation attendue

Séparer runtime Airflow du backend web.

## Dépendances et fichiers liés

- **F76** — `analytics/dbt/dbt_project.yml`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Installation reproductible et DAGs importables.

## Livraison

Créer ou compléter le fichier cible `orchestration/requirements.txt` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
