# F14 — infra/kafka/init_topics.py

**Phase 02 : Infrastructure et base serving**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Provisionnement idempotent du broker.

## Contrat : entrées, sorties et interface

Lire topics.yaml via admin client ; create_topics, describe_topics.

## Implémentation attendue

Créer uniquement si absent ; sur divergence de partitions/retention, signaler et ne pas effacer.

## Dépendances et fichiers liés

- **F09** — `config/topics.yaml`
- **F13** — `infra/compose.yml`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Relance sans mutation destructive ; vérification de configuration.

## Livraison

Créer ou compléter le fichier cible `infra/kafka/init_topics.py` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
