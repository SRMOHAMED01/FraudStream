# F38 — flink-jobs/src/main/java/com/fraudstream/state/AccountHistory.java

**Phase 04 : Streaming Flink**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Abstraction logique historique et calcul de features.

## Contrat : entrées, sorties et interface

features(tx, observedPast); add(tx); evictBefore(cutoff).

## Implémentation attendue

État borné 5 min + marge ; filtre strict timestamp/UUID ; cap par compte et métrique ; isoler logique pure testable.

## Dépendances et fichiers liés

- **F31** — `flink-jobs/src/main/java/com/fraudstream/model/Transaction.java`
- **F32** — `flink-jobs/src/main/java/com/fraudstream/model/Features.java`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Comptes séparés, aucun futur, eviction correcte.

## Livraison

Créer ou compléter le fichier cible `flink-jobs/src/main/java/com/fraudstream/state/AccountHistory.java` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
