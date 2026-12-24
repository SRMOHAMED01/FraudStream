# F35 — flink-jobs/src/main/java/com/fraudstream/source/RawKafkaDeserializer.java

**Phase 04 : Streaming Flink**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Adaptation du ConsumerRecord Kafka en RawRecord.

## Contrat : entrées, sorties et interface

KafkaRecordDeserializationSchema<RawRecord>; deserialize(record, Collector).

## Implémentation attendue

Ne pas parser ici ; copier bytes/headers nécessaires et métadonnées ; ne pas jeter de message.

## Dépendances et fichiers liés

- **F30** — `flink-jobs/src/main/java/com/fraudstream/model/RawRecord.java`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Octets invalides atteignent validation et DLQ.

## Livraison

Créer ou compléter le fichier cible `flink-jobs/src/main/java/com/fraudstream/source/RawKafkaDeserializer.java` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
