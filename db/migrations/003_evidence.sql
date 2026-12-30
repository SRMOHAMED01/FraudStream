-- Local synthetic evidence. Kafka coordinates are scoped to this broker's lifetime.
BEGIN;

CREATE TABLE IF NOT EXISTS stream_evidence (
    topic text NOT NULL,
    partition_id integer NOT NULL CHECK (partition_id >= 0),
    message_offset bigint NOT NULL CHECK (message_offset >= 0),
    payload_bytes bytea,
    document jsonb,
    archived_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY (topic, partition_id, message_offset)
);

CREATE OR REPLACE FUNCTION decode_evidence(payload bytea)
RETURNS jsonb LANGUAGE plpgsql IMMUTABLE STRICT AS $$
BEGIN
    RETURN convert_from(payload, 'UTF8')::jsonb;
EXCEPTION WHEN data_exception THEN
    RETURN NULL;
END;
$$;

CREATE INDEX IF NOT EXISTS stream_evidence_source_idx
    ON stream_evidence ((document -> 'source'))
    WHERE topic IN ('fraud.transactions.scored.v1', 'fraud.transactions.invalid.v1', 'fraud.transactions.late.v1');

CREATE INDEX IF NOT EXISTS stream_evidence_raw_id_idx
    ON stream_evidence ((document ->> 'transaction_id'))
    WHERE topic = 'fraud.transactions.raw.v1';

CREATE OR REPLACE VIEW raw_payment_reconciliation AS
WITH raw AS (
    SELECT partition_id, message_offset, document,
           jsonb_build_object('topic', topic, 'partition', partition_id, 'offset', message_offset) AS source
    FROM stream_evidence
    WHERE topic = 'fraud.transactions.raw.v1'
), outcomes AS (
    SELECT raw.*,
           coalesce(result.scored, false) AS scored,
           result.rejection
    FROM raw
    LEFT JOIN LATERAL (
        SELECT bool_or(evidence.topic = 'fraud.transactions.scored.v1') AS scored,
            CASE
                WHEN bool_or(evidence.document ->> 'kind' = 'CONFLICT') THEN 'conflict'
                WHEN bool_or(evidence.document ->> 'kind' = 'INVALID') THEN 'invalid'
                WHEN bool_or(evidence.document ->> 'kind' = 'LATE') THEN 'late'
            END AS rejection
        FROM stream_evidence AS evidence
        WHERE evidence.topic IN ('fraud.transactions.scored.v1', 'fraud.transactions.invalid.v1', 'fraud.transactions.late.v1')
          AND evidence.document -> 'source' = raw.source
    ) AS result ON true
)
SELECT partition_id, message_offset, document ->> 'transaction_id' AS transaction_id,
       CASE
           WHEN scored AND rejection IS NOT NULL THEN 'mixed_outcome'
           WHEN scored THEN 'scored'
           WHEN rejection IS NOT NULL THEN rejection
           WHEN EXISTS (
               SELECT 1 FROM stream_evidence AS earlier
               JOIN stream_evidence AS decision
                 ON decision.topic = 'fraud.transactions.scored.v1'
                AND decision.document -> 'source' = jsonb_build_object(
                    'topic', earlier.topic, 'partition', earlier.partition_id, 'offset', earlier.message_offset
                )
               WHERE earlier.topic = 'fraud.transactions.raw.v1'
                 AND earlier.partition_id = outcomes.partition_id
                 AND earlier.message_offset < outcomes.message_offset
                 AND earlier.document ->> 'transaction_id' = outcomes.document ->> 'transaction_id'
                 AND earlier.document - 'produced_at' = outcomes.document - 'produced_at'
           ) THEN 'replay'
           ELSE 'unresolved'
       END AS outcome
FROM outcomes;

COMMIT;
