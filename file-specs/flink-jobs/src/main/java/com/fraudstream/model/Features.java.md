# F32 — flink-jobs/src/main/java/com/fraudstream/model/Features.java

**Phase 04 : Streaming Flink**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Features calculées sans regard vers le futur.

## Contrat : entrées, sorties et interface

record Features(int countPrior5m,long sumPrior5m,boolean newDevice,boolean countryChange,long amountMinor).

## Implémentation attendue

Utiliser seulement événements observés antérieurs en temps métier ; définir ordre tie-break UUID.

## Dépendances et fichiers liés

- **F31** — `flink-jobs/src/main/java/com/fraudstream/model/Transaction.java`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Cas hors ordre ne lit jamais un événement futur.

## Livraison

Créer ou compléter le fichier cible `flink-jobs/src/main/java/com/fraudstream/model/Features.java` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
