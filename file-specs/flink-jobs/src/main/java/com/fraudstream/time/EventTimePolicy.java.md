# F37 — flink-jobs/src/main/java/com/fraudstream/time/EventTimePolicy.java

**Phase 04 : Streaming Flink**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Stratégie watermark et classification des événements tardifs.

## Contrat : entrées, sorties et interface

WatermarkStrategy<Transaction>; allowedOutOfOrder=10s et idleness=30s initialement.

## Implémentation attendue

Attribuer eventTimeMs après validation ; vérifier timestamp > currentWatermark au score ; facteurs documentés.

## Dépendances et fichiers liés

- **F29** — `flink-jobs/src/main/java/com/fraudstream/config/JobConfig.java`
- **F31** — `flink-jobs/src/main/java/com/fraudstream/model/Transaction.java`
- **F36** — `flink-jobs/src/main/java/com/fraudstream/operator/ValidateTransaction.java`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Partition inactive ne bloque pas indéfiniment les autres ; retards observés.

## Livraison

Créer ou compléter le fichier cible `flink-jobs/src/main/java/com/fraudstream/time/EventTimePolicy.java` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
