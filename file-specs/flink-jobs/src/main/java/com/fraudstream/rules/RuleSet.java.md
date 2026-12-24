# F39 — flink-jobs/src/main/java/com/fraudstream/rules/RuleSet.java

**Phase 04 : Streaming Flink**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Parser/validator de config de scoring.

## Contrat : entrées, sorties et interface

load(path): RuleSet; version(), evaluate(Features): Evaluation(score,reasons,action).

## Implémentation attendue

Poids et seuils versionnés, valeurs bornées, raisons déterministes ; aucune I/O bancaire.

## Dépendances et fichiers liés

- **F10** — `config/rules-v1.json`
- **F32** — `flink-jobs/src/main/java/com/fraudstream/model/Features.java`
- **F33** — `flink-jobs/src/main/java/com/fraudstream/model/Decision.java`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Même features/config donnent même résultat.

## Livraison

Créer ou compléter le fichier cible `flink-jobs/src/main/java/com/fraudstream/rules/RuleSet.java` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
