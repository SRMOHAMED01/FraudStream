# F72 — infra/iceberg/catalog.yaml

**Phase 08 : Lakehouse**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Configuration du service catalogue REST choisi.

## Contrat : entrées, sorties et interface

Warehouse URI, endpoint S3, auth, métadonnées durables (selon implementation).

## Implémentation attendue

Fixer implémentation/version compatible avec Flink et Trino ; tester create/write/read avant code métier.

## Dépendances et fichiers liés

- **F70** — `infra/compose.analytics.yml`
- **F71** — `infra/minio/init_buckets.sh`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Même table visible des deux moteurs.

## Livraison

Créer ou compléter le fichier cible `infra/iceberg/catalog.yaml` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
