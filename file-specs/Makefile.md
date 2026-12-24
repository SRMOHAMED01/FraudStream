# F18 — Makefile

**Phase 02 : Infrastructure et base serving**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Interface CLI développeur.

## Contrat : entrées, sorties et interface

up-core, migrate, seed, deploy-flink, smoke, unit, integration, benchmark, down.

## Implémentation attendue

Commandes reproductibles sans effacer les volumes par défaut ; profile analytics séparé.

## Dépendances et fichiers liés

- **F13** — `infra/compose.yml`
- **F14** — `infra/kafka/init_topics.py`
- **F16** — `db/migrations/001_serving.sql`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

make help liste les cibles ; smoke échoue si dépendance indisponible.

## Livraison

Créer ou compléter le fichier cible `Makefile` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
