# F10 — config/rules-v1.json

**Phase 01 : Contrats et décisions**  
**État : starter fourni** · FraudStream

## Responsabilité unique

Politique de scoring de démonstration versionnée.

## Contrat : entrées, sorties et interface

Poids de signaux synthétiques, seuils ALLOW/REVIEW/FLAG, version, fenêtre et unités.

## Implémentation attendue

Somme bornée à 100 ; aucun vrai seuil bancaire ; validation de config et version incluse dans chaque décision.

## Dépendances et fichiers liés

- **F06** — `contracts/decision.schema.json`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Un changement de politique nécessite nouvelle version et tests de fixtures.

## Livraison

Créer ou compléter le fichier cible `config/rules-v1.json` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
