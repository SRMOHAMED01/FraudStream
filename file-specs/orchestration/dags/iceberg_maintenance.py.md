# F88 — orchestration/dags/iceberg_maintenance.py

**Phase 09 : Analytics & orchestration**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Maintenance table format.

## Contrat : entrées, sorties et interface

Compaction et expiration snapshots selon politique de rétention, opérations catalog contrôlées.

## Implémentation attendue

Prévisualiser/allowlist tables ; jamais effacer fichier référencé ou checkpoint ; audit.

## Dépendances et fichiers liés

- **F72** — `infra/iceberg/catalog.yaml`
- **F74** — `lakehouse/ddl/001_tables.sql`
- **F85** — `orchestration/requirements.txt`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Exécution sur environnement de test préserve lecture récente.

## Livraison

Créer ou compléter le fichier cible `orchestration/dags/iceberg_maintenance.py` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
