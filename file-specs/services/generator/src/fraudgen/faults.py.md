# F25 — services/generator/src/fraudgen/faults.py

**Phase 03 : Production synthétique**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Injection contrôlée de défauts de données.

## Contrat : entrées, sorties et interface

inject(records, duplicate_rate, malformed_rate, late_rate) → Iterator[RawMessage].

## Implémentation attendue

Dupliquer UUID exact, modifier payload pour conflit, créer octets non JSON, décaler event_time ; marquer type dans journal de test séparé.

## Dépendances et fichiers liés

- **F24** — `services/generator/src/fraudgen/scenarios.py`
- **F07** — `contracts/rejected-event.schema.json`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Le nombre de défauts injectés est mesurable et reproductible.

## Livraison

Créer ou compléter le fichier cible `services/generator/src/fraudgen/faults.py` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
