# F26 — services/generator/src/fraudgen/producer.py

**Phase 03 : Production synthétique**  
**État : à implémenter** · FraudStream

## Responsabilité unique

Adaptateur Kafka du simulateur.

## Contrat : entrées, sorties et interface

KafkaProducerAdapter.send(topic,key,value,headers); flush(timeout).

## Implémentation attendue

ack callback, idempotence producteur et acks all ; key account_id pour raw, key transaction_id labels.

## Dépendances et fichiers liés

- **F09** — `config/topics.yaml`
- **F22** — `services/generator/src/fraudgen/settings.py`
- **F23** — `services/generator/src/fraudgen/models.py`

Les dépendances sont des liens d'architecture (contrats, composants ou tests) ; elles ne signifient pas toutes des imports directs. Respecter les frontières de couches et le plan de réalisation.

## Definition of Done

Les messages sont visibles, erreurs remontées, app termine sans silent drop.

## Livraison

Créer ou compléter le fichier cible `services/generator/src/fraudgen/producer.py` dans le dépôt final. Si un fichier se trouve déjà dans starter/, partir de ce contenu, vérifier ses hypothèses et compléter ses tests d'intégration. Ne pas considérer la fiche comme une implémentation.
