# F74 — lakehouse/ddl/001_tables.sql

**Phase 08 : Lakehouse**  
**État : à implémenter** · FraudStream

## Responsabilité unique

DDL logique Bronze/Silver.

## Contrat : entrées, sorties et interface

raw_messages, rejected_messages, scored_observations, late_transactions, labels (types et partitions).

## Implémentation attendue

Conserver position source, partition par jour UTC ; append-only, schéma versionné ; pas de PK physique prétendue.

## Dépendances et fichiers liés

- **F05** — `contracts/transaction.schema.json`
- **F06** — `contracts/decision.schema.json`
- **F07** — `contracts/rejected-event.schema.json`
- **F08** — `contracts/label.schema.json`
- **F72** — `infra/iceberg/catalog.yaml`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Trino lit toutes tables avec types et dates corrects.

## Livraison

Créer ou compléter le fichier cible `lakehouse/ddl/001_tables.sql` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
