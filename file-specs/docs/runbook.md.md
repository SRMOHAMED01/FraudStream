# F04 — docs/runbook.md

**Phase 01 : Contrats et décisions**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Procédure de récupération et incidents de démonstration.

## Contrat : entrées, sorties et interface

Lag, panne PG, perte worker, conflits, late events, corruption de checkpoint.

## Implémentation attendue

Documenter diagnostic → isolation → reprise → réconciliation ; le reset d’offset est un run séparé, jamais une correction improvisée.

## Dépendances et fichiers liés

- **F02** — `docs/architecture.md`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Un autre développeur peut suivre une panne et produire un rapport.

## Livraison

Créer ou compléter le fichier cible `docs/runbook.md` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
