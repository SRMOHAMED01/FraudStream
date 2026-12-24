# F43 — infra/flink/submit_job.sh

**Phase 04 : Streaming Flink**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Soumission contrôlée du jar.

## Contrat : entrées, sorties et interface

CLI Flink run avec class, jar et paramètres ; option savepoint explicite.

## Implémentation attendue

Attendre cluster healthy ; détecter job déjà lancé ; exit en erreur ; ne pas démarrer deux writers identiques.

## Dépendances et fichiers liés

- **F15** — `infra/flink/flink-conf.yaml`
- **F28** — `flink-jobs/pom.xml`
- **F42** — `flink-jobs/src/main/java/com/fraudstream/FraudStreamingJob.java`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Une exécution soumet le job ; relance n’engendre pas de doublon non contrôlé.

## Livraison

Créer ou compléter le fichier cible `infra/flink/submit_job.sh` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
