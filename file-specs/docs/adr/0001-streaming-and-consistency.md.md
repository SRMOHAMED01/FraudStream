# F03 — docs/adr/0001-streaming-and-consistency.md

**Phase 01 : Contrats et décisions**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Registre des décisions techniques.

## Contrat : entrées, sorties et interface

Choix Flink vs Spark, Iceberg vs Delta, delivery at-least-once vs transactionnel, Redis optionnel.

## Implémentation attendue

Consigner contexte, options, conséquences et conditions de révision ; latence de visibilité dépend des checkpoints transactionnels.

## Dépendances et fichiers liés

- **F02** — `docs/architecture.md`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Les garanties sont correctement limitées à chaque frontière.

## Livraison

Créer ou compléter le fichier cible `docs/adr/0001-streaming-and-consistency.md` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
