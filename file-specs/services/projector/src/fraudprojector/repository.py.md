# F48 — services/projector/src/fraudprojector/repository.py

**Phase 05 : Projection idempotente**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Projection PostgreSQL idempotente.

## Contrat : entrées, sorties et interface

apply(decision, position) → INSERTED/DUPLICATE/CONFLICT ; une transaction SQL.

## Implémentation attendue

Vérifier canonical_input_hash et canonical_decision_hash, insérer identity, comparer hash, insérer decision/case si REVIEW/FLAG ; enregistrer conflit durable ; never overwrite.

## Dépendances et fichiers liés

- **F16** — `db/migrations/001_serving.sql`
- **F06** — `contracts/decision.schema.json`
- **F47** — `services/projector/src/fraudprojector/settings.py`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Replay du même decision_id ne crée qu’une décision/cas ; crash SQL rollback.

## Livraison

Créer ou compléter le fichier cible `services/projector/src/fraudprojector/repository.py` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
