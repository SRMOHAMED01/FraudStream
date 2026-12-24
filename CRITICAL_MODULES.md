# FraudStream — spécification approfondie des modules critiques

Cette fiche complète les 97 fiches individuelles. Les extraits sont du pseudocode et des interfaces de conception, non une implémentation Flink exécutable.

## F36 — ValidateTransaction.java

**Pourquoi un opérateur distinct ?** Une erreur de désérialisation ne doit pas faire échouer le job ou fausser l'event-time.

```text
processElement(raw, ctx, out):
    try:
        obj = parseJson(raw.payload)
        validateContract(obj)
        assert business_fields_valid(obj)
        tx = mapTransaction(obj, raw.source_position)
        assert event_time_in_demo_horizon(tx.eventTimeMs)
        out.collect(tx)
    catch knownInvalidDataError as error:
        INVALID.collect(rejection(raw.position, reasonCode(error)))
        increment_invalid(reasonCode)
```

- Ne pas attraper et transformer en rejet les erreurs infrastructure (OOM, checkpoint, broken sink).
- Ne pas inventer un account_id/UUID pour un message invalide.
- Source position conservée pour archive et troubleshooting.
- Test : enchaîner bytes non-JSON, champ manquant, timestamp aberrant, message valide. Le dernier atteint le score.

## F40 — AccountScoreFunction.java

| État | Clé | Valeur | Rétention |
|---|---|---|---|
| seen | account_id, UUID | canonical_input_hash | TTL lab 24h processing-time |
| observed_history | account_id, temps/UUID | données minimales de feature | 5 min + marge event-time, cap mémoire |
| counters | scope opérateur | counts de sorties/erreurs | métriques, pas partie du métier |

```text
processElement(tx, ctx, out):
    priorHash = seen.get(tx.id)
    if priorHash exists:
        if priorHash == tx.inputHash: count_duplicate(); return
        CONFLICT.collect(rejected(tx.position)); return
    if tx.eventTimeMs <= ctx.currentWatermark:
        LATE.collect(rejected(tx.position, watermark)); return
    past = observed_history.filter(
        candidate precedes tx by (eventTimeMs, transactionId)
        and candidate.eventTimeMs >= tx.eventTimeMs - featureWindow
    )
    features = compute(past, tx)
    evaluation = ruleSet.evaluate(features)
    decision = construct_and_hash(tx, evaluation, features, policyVersion, pipelineVersion)
    seen.put(tx.id, tx.inputHash)
    observed_history.add(tx)
    register_event_time_cleanup()
    out.collect(decision)
```

**Invariants** : état par compte, pas de feature calculée sur événement futur, late event non perdu, pas de décision écrasée. Un out-of-order reçu à temps peut modifier la perception future sans modifier une ancienne décision online ; offline recomputation versionnée si nécessaire. L'UID opérateur et schéma state sont versionnés pour restauration.

## F42 — FraudStreamingJob.java

**Composition root** uniquement.

```text
env = execution_environment(config)
configure_checkpoints(env, storage_uri, interval, restart)
raw = kafka_source(raw_deserializer, config).uid("raw-source")
validated = raw.process(ValidateTransaction).uid("normalize-v1")
timed = validated.assign_event_time_strategy(EventTimePolicy)
scored = timed.key_by(account_id).process(AccountScoreFunction).uid("score-v1")
scored.sink_to(decisionSink)
validated.invalid.sink_to(invalidSink)
scored.conflict.sink_to(invalidSink)
scored.late.sink_to(lateSink)
execute("fraudstream-online")
```

Ne pas faire de requêtes DB synchones par transaction. Kafka est l'interface de sortie durable. En test, utiliser implémentation de connecteur compatible avec version exacte. Les offsets et snapshots appartiennent au job ; ne pas les effacer lors d'une relance normale.

## F48/F49 — repository et consumer

**Frontière atomique** : DB transaction de projection, puis commit offset Kafka.

```text
apply(decision, sourcePosition):
    begin db transaction
    insert transaction_identity if absent
    existing = select identity for transaction_id
    if hash/account mismatch:
        insert projection_conflicts if absent
        commit; return CONFLICT
    insert decisions if absent
    stored = select decision by decision_id
    if stored canonical_hash differs:
        insert projection_conflicts if absent
        commit; return CONFLICT
    if decision.action in REVIEW, FLAG:
        insert case with stable case_id if absent
    commit; return INSERTED or DUPLICATE

consumer:
    poll record
    validate decision.schema.json
    result = repository.apply(decision, sourcePosition)
    commit offset only after durable processing outcome
```

Si erreur schema du scored topic : ne jamais commiter silencieusement ; envoyer vers quarantaine durable ou bloquer partition avec alerte selon runbook. Commit d'offset par partition dans l'ordre. Si processing batch, ne pas avancer au-delà d'un message en échec. F67 vérifie scénario post-COMMIT/pre-offset.

## F58 — transition de cas analyste

- Entrée: case_id, principal, status, expected_version.
- SQL UPDATE avec condition case_id et row_version=expected_version, incrément version.
- Si aucune ligne : distinguer not found et conflit sans fuite, HTTP 404/409.
- Insert case_audit et outbox (si feature activée) dans même transaction.
- Retourner CaseView. La décision originale n'est jamais modifiée.

## F75/F80/F87 — archive et réconciliation

1. Bronze conserve la position originale et le payload protégé. Le grain est message, non transaction.
2. Silver reçoit observations de décision, rejet, late et labels.
3. Canonical view groupe par decision_id/canonical_hash ; plusieurs hashes différents créent une catégorie conflit, exclue des KPIs jusqu'à résolution.
4. Airflow réconciliation par intervalle logique vérifie :
   - raw positions vs classifications ; surplus imputables à duplication physique.
   - canonical decision IDs vs PG decision IDs.
   - compteurs labels, late, invalid et backlog.
5. Le rapport inclut expected_count, observed_count, missing IDs techniques autorisés, unresolved_count, freshness. Ne pas rouvrir automatiquement une décision métier.

## F93/F94 — preuves de performance

Benchmarker à taux imposé en enregistrant seed/run id, matériel, versions, partitionnement, slots, checkpoints et mode de livraison. Mesurer au moins latence produced_at→commit DB avec horloges cohérentes, p95/p99, débit effectivement persistant, erreurs et récupération après panne. Une latence moteur seule n'est pas E2E. Les pourcentiles sont calculés sur événements observés, séparant les timeouts/pertes ; rapporter ces derniers. Aucun résultat fictif ne doit être publié.
