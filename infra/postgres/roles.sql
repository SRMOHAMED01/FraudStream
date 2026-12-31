\getenv projector_password PROJECTOR_DB_PASSWORD
\getenv evidence_password EVIDENCE_DB_PASSWORD
\getenv api_password API_DB_PASSWORD
\getenv history_password HISTORY_DB_PASSWORD

BEGIN;
SELECT format('CREATE ROLE %I LOGIN', role_name)
FROM unnest(ARRAY['fraud_projector','fraud_evidence','fraud_api','fraud_history']) AS role_name
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = role_name)
\gexec

ALTER ROLE fraud_projector PASSWORD :'projector_password';
ALTER ROLE fraud_evidence PASSWORD :'evidence_password';
ALTER ROLE fraud_api PASSWORD :'api_password';
ALTER ROLE fraud_history PASSWORD :'history_password';

REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO fraud_projector, fraud_evidence, fraud_api, fraud_history;

GRANT SELECT, INSERT ON transaction_identity, decisions, cases, projection_conflicts TO fraud_projector;
GRANT UPDATE(account_id) ON transaction_identity TO fraud_projector;
GRANT USAGE ON SEQUENCE projection_conflicts_incident_id_seq TO fraud_projector;

GRANT SELECT, INSERT ON stream_evidence TO fraud_evidence;

GRANT SELECT ON transaction_identity, decisions, cases, case_audit, raw_payment_reconciliation TO fraud_api;
GRANT SELECT(topic, document) ON stream_evidence TO fraud_api;
GRANT UPDATE(status, row_version, updated_at) ON cases TO fraud_api;
GRANT INSERT ON case_audit TO fraud_api;
GRANT USAGE ON SEQUENCE case_audit_audit_id_seq TO fraud_api;
GRANT SELECT, INSERT ON analyst_profiles TO fraud_api;
GRANT UPDATE(display_name, timezone, start_page) ON analyst_profiles TO fraud_api;

GRANT SELECT ON stream_evidence, decisions TO fraud_history;
COMMIT;
