# F16 — db/migrations/001_serving.sql

**Phase 02 : Infrastructure et base serving**  
**État : starter fourni** · FraudStream

## Responsabilité unique

Schéma de serving source de vérité métier des cas.

## Contrat : entrées, sorties et interface

transaction_identity, decisions, cases, case_audit, projection_conflicts, indexes.

## Implémentation attendue

Contraintes uniques et FK ; politique v1 sur action/score ; décision immuable ; commits atomiques.

## Dépendances et fichiers liés

- **F06** — `contracts/decision.schema.json`
- **F10** — `config/rules-v1.json`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Migration vide réussit ; doublon refusé ; état cas versionné.

## Livraison

Créer ou compléter le fichier cible `db/migrations/001_serving.sql` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
