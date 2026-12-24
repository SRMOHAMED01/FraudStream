# F47 — services/projector/src/fraudprojector/settings.py

**Phase 05 : Projection idempotente**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Configuration du consumer et DB.

## Contrat : entrées, sorties et interface

ProjectorSettings.from_env(): group, topic, DSN, isolation.level, poll timeout.

## Implémentation attendue

Désactiver auto commit ; utiliser read_committed seulement si mode transactionnel ; config sûre.

## Dépendances et fichiers liés

- **F09** — `config/topics.yaml`
- **F11** — `.env.example`
- **F44** — `services/projector/pyproject.toml`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Mauvais DSN et topic absents rapportés explicitement.

## Livraison

Créer ou compléter le fichier cible `services/projector/src/fraudprojector/settings.py` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
