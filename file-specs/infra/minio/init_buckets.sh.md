# F71 — infra/minio/init_buckets.sh

**Phase 08 : Lakehouse**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Provisionnement stockage objet.

## Contrat : entrées, sorties et interface

Buckets warehouse, checkpoints éventuellement, artifacts ; endpoint/user via env.

## Implémentation attendue

Idempotent ; buckets privés et credentials services ; pas de purge automatique.

## Dépendances et fichiers liés

- **F70** — `infra/compose.analytics.yml`
- **F11** — `.env.example`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Relance ne supprime aucune donnée.

## Livraison

Créer ou compléter le fichier cible `infra/minio/init_buckets.sh` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
