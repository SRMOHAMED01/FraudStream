# F95 — .github/workflows/ci.yml

**Phase 10 : Observabilité, CI & benchmark**  
**État : à implémenter** · FraudStream

## Responsabilité unique

CI lint/build/test.

## Contrat : entrées, sorties et interface

Validation JSON schemas, Python unit, Maven tests, compose config, intégration séparée.

## Implémentation attendue

Ne pas publier images avec tests en échec ; secrets CI dédiés ; pas de charge destructive sur PR.

## Dépendances et fichiers liés

- **F05** — `contracts/transaction.schema.json`
- **F19** — `services/generator/pyproject.toml`
- **F28** — `flink-jobs/pom.xml`
- **F44** — `services/projector/pyproject.toml`
- **F52** — `services/api/pyproject.toml`
- **F65** — `flink-jobs/src/test/java/com/fraudstream/RuleSetTest.java`
- **F66** — `flink-jobs/src/test/java/com/fraudstream/AccountScoreFunctionTest.java`
- **F67** — `tests/integration/test_projector.py`
- **F68** — `tests/integration/test_api.py`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Un commit invalidant schéma ou code bloque pipeline.

## Livraison

Créer ou compléter le fichier cible `.github/workflows/ci.yml` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
