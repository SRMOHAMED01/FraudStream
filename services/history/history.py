import argparse
import json
import logging
import os
import shutil
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import psycopg

EXPORTS = {
    "evidence": """
        SELECT topic, partition_id, message_offset, encode(payload_bytes, 'hex') AS payload_hex,
               document::text AS document_json, archived_at
        FROM stream_evidence ORDER BY topic, partition_id, message_offset
    """,
    "decisions": """
        SELECT decision_id, transaction_id, d.rules_version, d.pipeline_version, d.event_time,
               d.scored_at, d.persisted_at, d.risk_score, d.action, d.reasons::text AS reasons_json,
               d.features::text AS features_json
        FROM decisions d ORDER BY d.event_time, d.decision_id
    """,
}
TYPES = {
    "evidence": "CAST(partition_id AS INTEGER) AS partition_id, CAST(message_offset AS BIGINT) AS message_offset, "
                "CAST(archived_at AS TIMESTAMPTZ) AS archived_at",
    "decisions": "CAST(event_time AS TIMESTAMPTZ) AS event_time, CAST(scored_at AS TIMESTAMPTZ) AS scored_at, "
                 "CAST(persisted_at AS TIMESTAMPTZ) AS persisted_at, CAST(risk_score AS SMALLINT) AS risk_score",
}


def export(dsn, stage):
    with psycopg.connect(dsn, connect_timeout=5) as postgres:
        postgres.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
        for name, query in EXPORTS.items():
            with (stage / f"{name}.csv").open("wb") as file:
                with postgres.cursor().copy(f"COPY ({query}) TO STDOUT WITH (FORMAT CSV, HEADER)") as rows:
                    for chunk in rows:
                        file.write(chunk)


def compact(stage):
    with duckdb.connect() as analytics:
        analytics.execute("SET TimeZone = 'UTC'")
        for name in EXPORTS:
            incoming = stage / f"{name}.csv"
            relation = analytics.read_csv(str(incoming), header=True, all_varchar=True)
            relation.project(f"* REPLACE ({TYPES[name]})").write_parquet(
                str(stage / f"{name}.parquet"), compression="zstd",
            )
            incoming.unlink()
        evidence_count = analytics.execute(
            "SELECT count(*) FROM read_parquet(?)", [str(stage / "evidence.parquet")],
        ).fetchone()[0]
        decision_path = str(stage / "decisions.parquet")
        decision_count = analytics.execute("SELECT count(*) FROM read_parquet(?)", [decision_path]).fetchone()[0]
        hourly = analytics.execute("""
            WITH hourly AS (
                SELECT date_trunc('hour', event_time::TIMESTAMPTZ) AS hour, action, count(*) AS payments
                FROM read_parquet(?) GROUP BY hour, action
            ), recent AS (SELECT DISTINCT hour FROM hourly ORDER BY hour DESC LIMIT 48)
            SELECT strftime(hour, '%Y-%m-%dT%H:%M:%SZ'), action, payments
            FROM hourly JOIN recent USING (hour) ORDER BY hour, action
        """, [decision_path]).fetchall()
    return {
        "evidence_records": evidence_count,
        "decisions": decision_count,
        "hourly": [{"hour": hour, "action": action, "payments": count} for hour, action, count in hourly],
    }


def publish(dsn, root, retention=8):
    snapshots = root / "snapshots"
    snapshots.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc)
    name = timestamp.strftime("%Y%m%dT%H%M%S%fZ")
    with tempfile.TemporaryDirectory(prefix=".snapshot-", dir=root) as temporary:
        stage = Path(temporary)
        data = stage / "data"
        data.mkdir()
        export(dsn, data)
        summary = compact(data)
        latest = root / "latest.json"
        if latest.exists():
            previous = json.loads(latest.read_text(encoding="utf-8"))
            if (previous["evidence_records"], previous["decisions"]) == (summary["evidence_records"], summary["decisions"]):
                return
        manifest = {**summary, "published_at": datetime.now(timezone.utc).isoformat(), "snapshot": name}
        (data / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        data.replace(snapshots / name)
        pending = stage / "latest.json"
        pending.write_text(json.dumps(manifest), encoding="utf-8")
        pending.replace(latest)
    complete = sorted(snapshots.glob("*/manifest.json"), reverse=True)
    for old in complete[max(2, retention):]:
        if not old.parent.is_symlink():
            shutil.rmtree(old.parent)
    logging.info("Published %s with %s decisions and %s evidence records", name,
                 manifest["decisions"], manifest["evidence_records"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--once", action="store_true")
    opts = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    dsn = os.environ["HISTORY_DSN"]
    root = Path(os.getenv("HISTORY_ROOT", "/lake"))
    interval = max(15, int(os.getenv("HISTORY_INTERVAL_SECONDS", "60")))
    if opts.once:
        publish(dsn, root)
        return
    while True:
        try:
            publish(dsn, root)
        except (OSError, psycopg.Error, duckdb.Error):
            logging.exception("Historical snapshot could not be published")
        time.sleep(interval)


if __name__ == "__main__":
    main()
