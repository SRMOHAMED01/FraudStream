# F75 — flink-jobs/src/main/java/com/fraudstream/lake/LakeWriterJob.java

**Phase 08 : Lakehouse**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Job d’archivage indépendant.

## Contrat : entrées, sorties et interface

main(args); Kafka raw/scored/reject/late/labels → Iceberg sinks par table.

## Implémentation attendue

Checkpoints propres, metadata offsets et run_id ; stockage durable ; raw reste bytes ; aucune atomicité cross-table annoncée.

## Dépendances et fichiers liés

- **F28** — `flink-jobs/pom.xml`
- **F29** — `flink-jobs/src/main/java/com/fraudstream/config/JobConfig.java`
- **F35** — `flink-jobs/src/main/java/com/fraudstream/source/RawKafkaDeserializer.java`
- **F74** — `lakehouse/ddl/001_tables.sql`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Writer restart réconcilié ; retard n’affecte pas serving.

## Livraison

Créer ou compléter le fichier cible `flink-jobs/src/main/java/com/fraudstream/lake/LakeWriterJob.java` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
