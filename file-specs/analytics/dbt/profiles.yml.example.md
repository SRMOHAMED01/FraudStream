# F77 — analytics/dbt/profiles.yml.example

**Phase 09 : Analytics & orchestration**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Configuration connexion dbt/Trino.

## Contrat : entrées, sorties et interface

host, port, catalog, schema, auth vars env.

## Implémentation attendue

Aucun mot de passe ; timeout adapté ; local vs remote.

## Dépendances et fichiers liés

- **F73** — `infra/trino/catalog/iceberg.properties`
- **F76** — `analytics/dbt/dbt_project.yml`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Connexion dbt debug après infrastructure.

## Livraison

Créer ou compléter le fichier cible `analytics/dbt/profiles.yml.example` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
