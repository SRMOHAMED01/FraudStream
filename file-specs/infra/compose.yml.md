# F13 — infra/compose.yml

**Phase 02 : Infrastructure et base serving**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Infrastructure core locale.

## Contrat : entrées, sorties et interface

Services Kafka KRaft, kafka-init, PostgreSQL, jobmanager, taskmanager, job-submit, generator, projector, API, UI.

## Implémentation attendue

Healthchecks, dépendances migrations/init, volumes durables et localhost pour ports exposés ; images pin après validation de compatibilité.

## Dépendances et fichiers liés

- **F09** — `config/topics.yaml`
- **F11** — `.env.example`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

docker compose config valide ; core healthy ; persistance après restart.

## Livraison

Créer ou compléter le fichier cible `infra/compose.yml` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
