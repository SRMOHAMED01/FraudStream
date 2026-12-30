from __future__ import annotations

import argparse
import json
import sys
from collections import Counter

from .faults import inject
from .scenarios import generate, generate_profiles
from .settings import GeneratorSettings


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="fraudgen")
    parser.add_argument("--count", type=int)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--start-time")
    parser.add_argument("--brokers")
    parser.add_argument("--scenario-set", choices=("profiles", "legacy"))
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--duplicate-rate", type=float)
    parser.add_argument("--malformed-rate", type=float)
    parser.add_argument("--late-rate", type=float)
    return parser


def main(args=None) -> int:
    parser = build_parser()
    parsed = parser.parse_args(args)
    try:
        overrides = {name: value for name, value in vars(parsed).items() if name != "dry_run" and value is not None}
        settings = GeneratorSettings(**overrides)
        scenario_generator = generate_profiles if settings.scenario_set == "profiles" else generate
        records = scenario_generator(settings.seed, settings.count, settings.start_time)
        records = inject(records, settings.seed, settings.duplicate_rate, settings.malformed_rate, settings.late_rate)

        if parsed.dry_run:
            records = list(records)
            print(json.dumps({
                "count": len(records),
                "valid_transactions": sum("transaction" in r and not r.get("malformed") for r in records),
                "malformed": sum(r.get("malformed", False) for r in records),
                "duplicates": sum(r.get("duplicate_injected", False) for r in records),
                "late": sum(r.get("late_injected", False) for r in records),
                "scenarios": dict(Counter(r["scenario"] for r in records if not r.get("malformed"))),
            }, sort_keys=True))
            return 0

        from .producer import send_records

        result = send_records(settings.brokers, settings.raw_topic, settings.labels_topic, records)
        print(json.dumps(result, sort_keys=True))
        return 1 if result["failed"] else 0
    except Exception as exc:
        print(f"fraudgen error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
