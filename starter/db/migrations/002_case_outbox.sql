-- Optional V3 case event relay. PostgreSQL starter DDL; requires 001.
BEGIN;
CREATE TABLE case_outbox (
  outbox_id uuid PRIMARY KEY,
  case_id uuid NOT NULL REFERENCES cases(case_id),
  event_type text NOT NULL,
  payload jsonb NOT NULL CHECK (jsonb_typeof(payload) = 'object'),
  occurred_at timestamptz NOT NULL DEFAULT now(),
  published_at timestamptz,
  lease_until timestamptz,
  attempts integer NOT NULL DEFAULT 0 CHECK (attempts >= 0)
);
CREATE INDEX case_outbox_pending_idx ON case_outbox (occurred_at)
WHERE published_at IS NULL;
COMMIT;
