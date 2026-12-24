# F30 — flink-jobs/src/main/java/com/fraudstream/model/RawRecord.java

**Phase 04 : Streaming Flink**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Envelope source durable.

## Contrat : entrées, sorties et interface

record RawRecord(byte[] payload,String topic,int partition,long offset,long brokerTimestamp).

## Implémentation attendue

Préserver position même JSON invalide ; ne logguer aucun payload sensible.

## Dépendances et fichiers liés

- **F07** — `contracts/rejected-event.schema.json`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Test de construction avec record invalide mais position connue.

## Livraison

Créer ou compléter le fichier cible `flink-jobs/src/main/java/com/fraudstream/model/RawRecord.java` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
