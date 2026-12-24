# F40 — flink-jobs/src/main/java/com/fraudstream/operator/AccountScoreFunction.java

**Phase 04 : Streaming Flink**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Opérateur stateful principal.

## Contrat : entrées, sorties et interface

KeyedProcessFunction<String,Transaction,Decision>; MapState<UUID,Hash>, historique, timers; LATE/CONFLICT outputs.

## Implémentation attendue

Check dedup par accountId ; hash mismatch quarantine ; late routing ; calcul avant mise à jour ; TTL 24h et cleanup event-time ; score online provisoire.

## Dépendances et fichiers liés

- **F31** — `flink-jobs/src/main/java/com/fraudstream/model/Transaction.java`
- **F33** — `flink-jobs/src/main/java/com/fraudstream/model/Decision.java`
- **F34** — `flink-jobs/src/main/java/com/fraudstream/model/RejectedEvent.java`
- **F37** — `flink-jobs/src/main/java/com/fraudstream/time/EventTimePolicy.java`
- **F38** — `flink-jobs/src/main/java/com/fraudstream/state/AccountHistory.java`
- **F39** — `flink-jobs/src/main/java/com/fraudstream/rules/RuleSet.java`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Doublon exact sans seconde décision ; conflit isolé ; out-of-order correctement traité.

## Livraison

Créer ou compléter le fichier cible `flink-jobs/src/main/java/com/fraudstream/operator/AccountScoreFunction.java` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
