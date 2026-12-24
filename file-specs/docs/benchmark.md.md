# F96 — docs/benchmark.md

**Phase 10 : Observabilité, CI & benchmark**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Template de rapport et limites.

## Contrat : entrées, sorties et interface

Matériel, versions, paramétrage Flink, débit, CPU/RAM, p95/p99, transactions visibles, mode delivery.

## Implémentation attendue

Mettre N/A tant que non mesuré ; comparer baseline et transactional, indiquer coût de checkpoint.

## Dépendances et fichiers liés

- **F93** — `tests/load/benchmark.py`
- **F94** — `tests/chaos/test_recovery.py`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Aucun chiffre de performance inventé.

## Livraison

Créer ou compléter le fichier cible `docs/benchmark.md` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
