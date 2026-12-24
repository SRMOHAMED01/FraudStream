# F41 — flink-jobs/src/main/java/com/fraudstream/sink/KafkaSinks.java

**Phase 04 : Streaming Flink**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Factories des sinks scored/invalid/late.

## Contrat : entrées, sorties et interface

decisionSink(config), rejectedSink(topic); serializers et mode de livraison.

## Implémentation attendue

Key transaction_id décision, position source DLQ ; at-least-once MVP, mode transactional distinct avec prefix unique et read_committed downstream.

## Dépendances et fichiers liés

- **F06** — `contracts/decision.schema.json`
- **F07** — `contracts/rejected-event.schema.json`
- **F09** — `config/topics.yaml`
- **F29** — `flink-jobs/src/main/java/com/fraudstream/config/JobConfig.java`
- **F33** — `flink-jobs/src/main/java/com/fraudstream/model/Decision.java`
- **F34** — `flink-jobs/src/main/java/com/fraudstream/model/RejectedEvent.java`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Messages JSON conformes ; modes testés séparément et latence documentée.

## Livraison

Créer ou compléter le fichier cible `flink-jobs/src/main/java/com/fraudstream/sink/KafkaSinks.java` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
