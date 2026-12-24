# F17 — db/migrations/002_case_outbox.sql

**Phase 02 : Infrastructure et base serving**  
**État : starter fourni** · FraudStream

## Responsabilité unique

Extension publication asynchrone transitions analystes.

## Contrat : entrées, sorties et interface

outbox_id, case_id, event_type, payload, occurred_at, published_at.

## Implémentation attendue

Insérer dans transaction de changement de cas ; publisher retry par ID, compensation si échec.

## Dépendances et fichiers liés

- **F16** — `db/migrations/001_serving.sql`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Crash après commit ne perd pas l’événement ; publication en doublon neutralisée.

## Livraison

Créer ou compléter le fichier cible `db/migrations/002_case_outbox.sql` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
