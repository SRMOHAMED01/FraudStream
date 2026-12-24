# F09 — config/topics.yaml

**Phase 01 : Contrats et décisions**  
**État : starter fourni** · FraudStream

## Responsabilité unique

Dictionnaire exécutable des topics et paramètres.

## Contrat : entrées, sorties et interface

raw/scored/invalid/late/labels v1 et case events optionnel, key, partitions, RF local, retention_ms.

## Implémentation attendue

Initialiser de manière idempotente ; raw accepte octets, autres topics contractuels ; 3 partitions locales.

## Dépendances et fichiers liés

- **F05** — `contracts/transaction.schema.json`
- **F06** — `contracts/decision.schema.json`
- **F07** — `contracts/rejected-event.schema.json`
- **F08** — `contracts/label.schema.json`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Deux exécutions de l’init ne recréent ni ne suppriment des topics.

## Livraison

Créer ou compléter le fichier cible `config/topics.yaml` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
