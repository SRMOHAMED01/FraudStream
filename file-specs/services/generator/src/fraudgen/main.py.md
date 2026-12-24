# F27 — services/generator/src/fraudgen/main.py

**Phase 03 : Production synthétique**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Entrypoint CLI de génération.

## Contrat : entrées, sorties et interface

main(args); modes normal/fault/load, seed/rate/count, output run-summary.json.

## Implémentation attendue

Réguler débit par horloge monotone ; produire labels indépendamment ; métriques d’erreurs.

## Dépendances et fichiers liés

- **F22** — `services/generator/src/fraudgen/settings.py`
- **F24** — `services/generator/src/fraudgen/scenarios.py`
- **F25** — `services/generator/src/fraudgen/faults.py`
- **F26** — `services/generator/src/fraudgen/producer.py`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

100 événements attendus + défauts quantifiés, exit nonzero si delivery error.

## Livraison

Créer ou compléter le fichier cible `services/generator/src/fraudgen/main.py` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
