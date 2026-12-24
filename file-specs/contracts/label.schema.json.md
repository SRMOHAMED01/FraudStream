# F08 — contracts/label.schema.json

**Phase 01 : Contrats et décisions**  
**État : starter fourni** · FraudStream

## Responsabilité unique

Contrat indépendant de vérité terrain synthétique.

## Contrat : entrées, sorties et interface

transaction_id, is_fraud, scenario, label_available_at.

## Implémentation attendue

Aucune feature du scoring ne dépend du label ; utiliser labels seulement en évaluation as-of.

## Dépendances et fichiers liés

- **F05** — `contracts/transaction.schema.json`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Impossible de joindre le label au flux online par configuration du job.

## Livraison

Créer ou compléter le fichier cible `contracts/label.schema.json` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
