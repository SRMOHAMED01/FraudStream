# F22 — services/generator/src/fraudgen/settings.py

**Phase 03 : Production synthétique**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Configuration typée du simulateur.

## Contrat : entrées, sorties et interface

GeneratorSettings.from_env(): seed, rate, count, brokers, topics, scénario.

## Implémentation attendue

Valider rate>0 et count positif ; ne jamais imprimer DSN/secrets.

## Dépendances et fichiers liés

- **F11** — `.env.example`
- **F09** — `config/topics.yaml`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Variables invalides échouent avant production.

## Livraison

Créer ou compléter le fichier cible `services/generator/src/fraudgen/settings.py` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
