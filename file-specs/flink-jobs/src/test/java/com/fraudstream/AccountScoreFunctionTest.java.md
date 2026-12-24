# F66 — flink-jobs/src/test/java/com/fraudstream/AccountScoreFunctionTest.java

**Phase 07 : Tests MVP**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Tests du state et du temps événementiel.

## Contrat : entrées, sorties et interface

Harness compatible Flink ou MiniCluster ; suites F01-F06.

## Implémentation attendue

Émettre timestamps contrôlés ; vérifier dedup, conflit, late, no future et eviction.

## Dépendances et fichiers liés

- **F40** — `flink-jobs/src/main/java/com/fraudstream/operator/AccountScoreFunction.java`
- **F64** — `tests/fixtures/transactions.jsonl`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Toutes les sorties et état sont déterministes dans données de test.

## Livraison

Créer ou compléter le fichier cible `flink-jobs/src/test/java/com/fraudstream/AccountScoreFunctionTest.java` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
