# F34 — flink-jobs/src/main/java/com/fraudstream/model/RejectedEvent.java

**Phase 04 : Streaming Flink**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Objet rejet ou retard.

## Contrat : entrées, sorties et interface

record RejectedEvent(source,errorCode,observedAt,watermark,payloadRef).

## Implémentation attendue

Ne pas perdre coordonnées Kafka ; payload contrôlé, erreur bornée.

## Dépendances et fichiers liés

- **F07** — `contracts/rejected-event.schema.json`
- **F30** — `flink-jobs/src/main/java/com/fraudstream/model/RawRecord.java`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Enveloppe valide même si parsing échoue.

## Livraison

Créer ou compléter le fichier cible `flink-jobs/src/main/java/com/fraudstream/model/RejectedEvent.java` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
