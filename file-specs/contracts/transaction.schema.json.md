# F05 — contracts/transaction.schema.json

**Phase 01 : Contrats et décisions**  
**État : starter fourni** · FraudStream

## Responsabilité unique

Contrat canonique d’une transaction valide.

## Contrat : entrées, sorties et interface

JSON Schema Draft 2020-12: UUID, account_id, event_time UTC, produced_at, amount_minor, MAD, country, device.

## Implémentation attendue

Valider type et format avant timestamp Flink ; refuser champs absents et montant <=0 ; version v1 immuable.

## Dépendances et fichiers liés

- Aucune dépendance interne préalable.

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Les fixtures valides passent, les cas invalides échouent.

## Livraison

Créer ou compléter le fichier cible `contracts/transaction.schema.json` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
