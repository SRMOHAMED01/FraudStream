# F70 — infra/compose.analytics.yml

**Phase 08 : Lakehouse**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Extension Lakehouse et analytics.

## Contrat : entrées, sorties et interface

MinIO, catalogue REST, Trino, lake-writer job, dbt, Airflow.

## Implémentation attendue

Partager même catalogue/S3 ; volumes et health ; modèle séparé du core.

## Dépendances et fichiers liés

- **F13** — `infra/compose.yml`
- **F11** — `.env.example`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Compose analytics démarre sans bloquer les décisions en ligne.

## Livraison

Créer ou compléter le fichier cible `infra/compose.analytics.yml` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
