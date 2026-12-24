# F65 — flink-jobs/src/test/java/com/fraudstream/RuleSetTest.java

**Phase 07 : Tests MVP**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Tests unitaires policy score.

## Contrat : entrées, sorties et interface

Fixtures features et RuleSet.evaluate.

## Implémentation attendue

Cas seuils, score max, raisons, mauvais config.

## Dépendances et fichiers liés

- **F39** — `flink-jobs/src/main/java/com/fraudstream/rules/RuleSet.java`
- **F10** — `config/rules-v1.json`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

JUnit passe sans cluster.

## Livraison

Créer ou compléter le fichier cible `flink-jobs/src/test/java/com/fraudstream/RuleSetTest.java` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
