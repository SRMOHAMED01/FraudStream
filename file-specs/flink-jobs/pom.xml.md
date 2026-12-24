# F28 — flink-jobs/pom.xml

**Phase 04 : Streaming Flink**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Build Maven du job streaming et du writer.

## Contrat : entrées, sorties et interface

JDK/Flink runtime, connector Kafka, JSON parser/schema, Iceberg runtime compatible, JUnit, shade plugin.

## Implémentation attendue

Marquer runtime Flink provided ; construire artefact jar avec dépendances compatibles ; pas de version latest.

## Dépendances et fichiers liés

- **F05** — `contracts/transaction.schema.json`
- **F06** — `contracts/decision.schema.json`
- **F15** — `infra/flink/flink-conf.yaml`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

mvn test/package et smoke dans cluster validés avant livraison.

## Livraison

Créer ou compléter le fichier cible `flink-jobs/pom.xml` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
