# F42 — flink-jobs/src/main/java/com/fraudstream/FraudStreamingJob.java

**Phase 04 : Streaming Flink**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Composition du DAG streaming et entrypoint.

## Contrat : entrées, sorties et interface

main(args); source → validation → watermarks → keyBy(accountId) → score → sinks.

## Implémentation attendue

Définir operator UIDs, checkpoint/restart, side outputs ; ne pas appeler PG dans l’opérateur.

## Dépendances et fichiers liés

- **F29** — `flink-jobs/src/main/java/com/fraudstream/config/JobConfig.java`
- **F35** — `flink-jobs/src/main/java/com/fraudstream/source/RawKafkaDeserializer.java`
- **F36** — `flink-jobs/src/main/java/com/fraudstream/operator/ValidateTransaction.java`
- **F37** — `flink-jobs/src/main/java/com/fraudstream/time/EventTimePolicy.java`
- **F40** — `flink-jobs/src/main/java/com/fraudstream/operator/AccountScoreFunction.java`
- **F41** — `flink-jobs/src/main/java/com/fraudstream/sink/KafkaSinks.java`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Job démarre, traitement end-to-end et checkpoint visibles.

## Livraison

Créer ou compléter le fichier cible `flink-jobs/src/main/java/com/fraudstream/FraudStreamingJob.java` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
