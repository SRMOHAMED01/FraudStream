# F73 — infra/trino/catalog/iceberg.properties

**Phase 08 : Lakehouse**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Catalogue Trino pour Iceberg.

## Contrat : entrées, sorties et interface

connector.name=iceberg, REST catalog URI, stockage S3 et path-style selon version.

## Implémentation attendue

Variables secrets non commitées ; ne pas créer catalogue indépendant divergent.

## Dépendances et fichiers liés

- **F72** — `infra/iceberg/catalog.yaml`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

SELECT sur table écrite par Flink réussit.

## Livraison

Créer ou compléter le fichier cible `infra/trino/catalog/iceberg.properties` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
