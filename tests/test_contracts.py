import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from fraudgen.faults import inject
from fraudgen.scenarios import generate

CONTRACTS = Path("contracts")


def test_examples_and_generated_records_match_contracts():
    validators = {}
    for example in sorted((CONTRACTS / "examples").glob("*.json")):
        schema = json.loads((CONTRACTS / f"{example.stem}.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        validator.validate(json.loads(example.read_text(encoding="utf-8")))
        validators[example.stem] = validator

    start = "2026-01-01T00:00:00Z"
    records = list(generate(42, 100, start))
    assert records == list(generate(42, 100, start))
    assert len({record["transaction"]["transaction_id"] for record in records}) == 100
    for record in records:
        validators["transaction"].validate(record["transaction"])
        validators["label"].validate(record["label"])
    injected = list(inject(records, 42, 0.1, 0.1, 0.1))
    assert injected == list(inject(records, 42, 0.1, 0.1, 0.1))
    assert all(any(record.get(kind) for record in injected) for kind in ("malformed", "late_injected", "duplicate_injected"))
