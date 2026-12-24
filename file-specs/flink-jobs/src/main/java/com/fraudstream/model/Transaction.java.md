# F31 — flink-jobs/src/main/java/com/fraudstream/model/Transaction.java

**Phase 04 : Streaming Flink**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Modèle métier immuable de transaction validée.

## Contrat : entrées, sorties et interface

record Transaction(UUID id,String accountId,long eventTimeMs,long producedAtMs,long amountMinor,...,SourcePosition source).

## Implémentation attendue

Éviter float monétaire ; timestamp parsé à UTC ; droit d’entrée seulement via parser.

## Dépendances et fichiers liés

- **F05** — `contracts/transaction.schema.json`
- **F30** — `flink-jobs/src/main/java/com/fraudstream/model/RawRecord.java`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Unités, UUID et égalité hash métier correctes.

## Livraison

Créer ou compléter le fichier cible `flink-jobs/src/main/java/com/fraudstream/model/Transaction.java` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
