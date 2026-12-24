# F33 — flink-jobs/src/main/java/com/fraudstream/model/Decision.java

**Phase 04 : Streaming Flink**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Objet résultat immutable.

## Contrat : entrées, sorties et interface

record Decision(id, transactionId, rulesVersion, pipelineVersion, score, action, reasons, features, channel, inputHash, decisionHash, source,...).

## Implémentation attendue

Hash canonique exclut horodatage calcul/commit et source technique ; action cohérente avec politique versionnée.

## Dépendances et fichiers liés

- **F06** — `contracts/decision.schema.json`
- **F31** — `flink-jobs/src/main/java/com/fraudstream/model/Transaction.java`
- **F32** — `flink-jobs/src/main/java/com/fraudstream/model/Features.java`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Sérialisation valide et ID stable au replay.

## Livraison

Créer ou compléter le fichier cible `flink-jobs/src/main/java/com/fraudstream/model/Decision.java` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
