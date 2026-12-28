"""Pure Python oracle for verifying the future Java/Flink RuleSet.
Not the production streaming engine. Signals are illustrative and precomputed.
"""
from pathlib import Path
import json
from typing import Iterable

RULES_FILE = Path(__file__).resolve().parent.parent / "config" / "rules-v1.json"

def score(signals: Iterable[str], policy: dict | None = None) -> dict:
    policy = policy or json.loads(RULES_FILE.read_text())
    reasons = sorted(set(signals))
    unknown = set(reasons) - set(policy["weights"])
    if unknown:
        raise ValueError(f"Unknown synthetic signals: {sorted(unknown)}")
    points = min(100, sum(policy["weights"][r] for r in reasons))
    d = policy["decision"]
    action = "FLAG" if points >= d["flag_min"] else "REVIEW" if points >= d["review_min"] else "ALLOW"
    return {"risk_score":points,"action":action,"reasons":reasons,"rules_version":policy["version"]}

if __name__ == "__main__":
    print(json.dumps(score(["DEMO_HIGH_AMOUNT","DEMO_VELOCITY"]), indent=2))
