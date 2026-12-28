CREATE TABLE IF NOT EXISTS raw_transactions (transaction_id VARCHAR, payload VARCHAR);
CREATE TABLE IF NOT EXISTS decisions (decision_id VARCHAR, transaction_id VARCHAR, risk_score INT, action VARCHAR);
