-- PostgreSQL serving schema. Compose applies migrations on database initialization.
BEGIN;
CREATE TABLE transaction_identity (
  transaction_id uuid PRIMARY KEY,
  account_id text NOT NULL,
  canonical_input_hash text NOT NULL CHECK (canonical_input_hash ~ '^[0-9a-f]{64}$')
);
CREATE TABLE decisions (
  decision_id text PRIMARY KEY,
  transaction_id uuid NOT NULL REFERENCES transaction_identity(transaction_id),
  rules_version text NOT NULL,
  pipeline_version text NOT NULL,
  canonical_hash text NOT NULL CHECK (canonical_hash ~ '^[0-9a-f]{64}$'),
  event_time timestamptz NOT NULL,
  produced_at timestamptz NOT NULL,
  scored_at timestamptz NOT NULL,
  persisted_at timestamptz NOT NULL DEFAULT now(),
  risk_score smallint NOT NULL CHECK (risk_score BETWEEN 0 AND 100),
  action text NOT NULL CHECK (action IN ('ALLOW','REVIEW','FLAG')),
  reasons jsonb NOT NULL CHECK (jsonb_typeof(reasons) = 'array'),
  features jsonb NOT NULL CHECK (jsonb_typeof(features) = 'object'),
  source_topic text NOT NULL,
  source_partition integer NOT NULL CHECK (source_partition >= 0),
  source_offset bigint NOT NULL CHECK (source_offset >= 0),
  UNIQUE (transaction_id, rules_version, pipeline_version),
  CHECK ((risk_score < 40 AND action = 'ALLOW') OR
         (risk_score BETWEEN 40 AND 74 AND action = 'REVIEW') OR
         (risk_score >= 75 AND action = 'FLAG'))
);
-- The CHECK above is the V1 demo policy; a policy change requires migration
-- or versioned validation outside this fixed constraint.
CREATE INDEX decisions_event_idx ON decisions (event_time DESC, decision_id DESC);
CREATE INDEX decisions_action_idx ON decisions (action, event_time DESC);
CREATE TABLE cases (
  case_id uuid PRIMARY KEY,
  decision_id text NOT NULL UNIQUE REFERENCES decisions(decision_id),
  status text NOT NULL DEFAULT 'OPEN'
    CHECK (status IN ('OPEN','IN_REVIEW','RESOLVED','DISMISSED')),
  assigned_to text,
  row_version integer NOT NULL DEFAULT 0,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE case_audit (
  audit_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  case_id uuid NOT NULL REFERENCES cases(case_id),
  actor_id text NOT NULL,
  previous_status text,
  new_status text NOT NULL,
  occurred_at timestamptz NOT NULL DEFAULT now(),
  reason text
);
CREATE TABLE projection_conflicts (
  incident_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  decision_id text,
  transaction_id uuid,
  reason_code text NOT NULL,
  incoming_hash text,
  existing_hash text,
  source_topic text NOT NULL,
  source_partition integer NOT NULL,
  source_offset bigint NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (source_topic, source_partition, source_offset, reason_code)
);
COMMIT;
-- Consumer transaction: insert transaction_identity with ON CONFLICT DO NOTHING;
-- compare account/input hash; insert decision ON CONFLICT DO NOTHING; compare
-- canonical_hash; create case only for REVIEW/FLAG. Commit DB, then Kafka offset.
-- If a conflicting identity/decision occurs, insert a durable conflict record
-- and never overwrite the original; explicit operational policy handles offset.
