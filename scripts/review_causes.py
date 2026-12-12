"""Count reviewed outcomes by target. Read a JSON array of final snapshots on stdin."""
import json
import sys
from collections import Counter

TARGETS = {"winner", "front_place", "ticket", "win5"}
CAUSES = {"data", "condition", "pace", "position", "stamina", "selection",
          "ticket", "execution", "other", "unknown"}


def summarize(rows):
    if not isinstance(rows, list):
        raise ValueError("expected a JSON array")
    seen = set()
    groups = {}
    for i, row in enumerate(rows, 1):
        def fail(message):
            raise ValueError(f"row {i}: {message}")

        if not isinstance(row, dict):
            fail("expected an object")
        for key in ("case_id", "revision", "target", "outcome", "evidence"):
            if not isinstance(row.get(key), str) or not row[key].strip():
                fail(f"missing {key}")
        case = row["case_id"].strip()
        target, outcome = row["target"], row["outcome"]
        if target not in TARGETS or outcome not in ("hit", "miss", "pending"):
            fail("invalid target or outcome")
        if (case, target) in seen:
            fail("duplicate case and target; select one final pre-race version")
        seen.add((case, target))
        cause = row.get("cause")
        if outcome == "miss":
            if not isinstance(cause, str) or cause not in CAUSES:
                fail("record one cause or unknown")
        elif cause is not None:
            fail("cause counts apply only to misses")
        group = groups.setdefault(target, dict(total=0, hit=0, miss=0, pending=0,
                                               causes=Counter()))
        group["total"] += 1
        group[outcome] += 1
        if outcome == "miss":
            group["causes"][cause] += 1
    return groups


if __name__ == "__main__":
    try:
        print(json.dumps(summarize(json.load(sys.stdin)), sort_keys=True))
    except ValueError as error:
        print(error, file=sys.stderr)
        sys.exit(2)
