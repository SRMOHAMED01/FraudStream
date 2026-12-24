# F36 — flink-jobs/src/main/java/com/fraudstream/operator/ValidateTransaction.java

**Phase 04 : Streaming Flink**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Validation et normalisation avant event-time.

## Contrat : entrées, sorties et interface

ProcessFunction<RawRecord, Transaction>; OutputTag<RejectedEvent> INVALID.

## Implémentation attendue

JSON parse et schema, validation métier, date plausible et UTC ; invalides side output ; compteur par code borné.

## Dépendances et fichiers liés

- **F05** — `contracts/transaction.schema.json`
- **F30** — `flink-jobs/src/main/java/com/fraudstream/model/RawRecord.java`
- **F31** — `flink-jobs/src/main/java/com/fraudstream/model/Transaction.java`
- **F34** — `flink-jobs/src/main/java/com/fraudstream/model/RejectedEvent.java`
- **F35** — `flink-jobs/src/main/java/com/fraudstream/source/RawKafkaDeserializer.java`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Message malformé suivi d’un valide ne fait pas tomber le job.

## Livraison

Créer ou compléter le fichier cible `flink-jobs/src/main/java/com/fraudstream/operator/ValidateTransaction.java` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
