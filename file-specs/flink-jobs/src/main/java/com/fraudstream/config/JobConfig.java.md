# F29 — flink-jobs/src/main/java/com/fraudstream/config/JobConfig.java

**Phase 04 : Streaming Flink**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Configuration de job et validations de démarrage.

## Contrat : entrées, sorties et interface

record JobConfig(brokers, topics, checkpointUri, parallelism, watermarkMs, idleMs, deliveryMode, ruleConfig).

## Implémentation attendue

Lire env/config, valider nombres/URIs ; transactionalIdPrefix unique si mode transactional.

## Dépendances et fichiers liés

- **F09** — `config/topics.yaml`
- **F10** — `config/rules-v1.json`
- **F15** — `infra/flink/flink-conf.yaml`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Config invalide refuse le lancement.

## Livraison

Créer ou compléter le fichier cible `flink-jobs/src/main/java/com/fraudstream/config/JobConfig.java` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
