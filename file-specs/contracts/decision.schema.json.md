# F06 — contracts/decision.schema.json

**Phase 01 : Contrats et décisions**  
**État : starter fourni** · FraudStream

## Responsabilité unique

Contrat du message de décision calculé.

## Contrat : entrées, sorties et interface

decision_id, transaction_id, rule/pipeline_version, risk_score, reasons, features, channel, canonical_input_hash, canonical_decision_hash, source offset, timestamps.

## Implémentation attendue

ID stable à partir transactionId + versions ; distinguer champs métier et horodatages techniques ; score entre 0 et 100.

## Dépendances et fichiers liés

- **F05** — `contracts/transaction.schema.json`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Une décision conforme peut être ingérée par projector ; conflit de contenu détectable.

## Livraison

Créer ou compléter le fichier cible `contracts/decision.schema.json` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
