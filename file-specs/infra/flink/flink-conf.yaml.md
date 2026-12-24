# F15 — infra/flink/flink-conf.yaml

**Phase 02 : Infrastructure et base serving**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Paramètres communs JobManager/TaskManager.

## Contrat : entrées, sorties et interface

Slots, mémoire, restart policy, checkpoint interval, URI durable, metrics reporter.

## Implémentation attendue

Valeurs initiales local et variables substituées ; IDs opérateurs stables côté job ; init du stockage avant démarrage.

## Dépendances et fichiers liés

- **F11** — `.env.example`
- **F13** — `infra/compose.yml`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Checkpoint terminé puis restart depuis checkpoint testé.

## Livraison

Créer ou compléter le fichier cible `infra/flink/flink-conf.yaml` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
