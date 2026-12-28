"""Reproduce the synthetic comparison with the Python standard library."""

import json
from pathlib import Path


def compare():

    from collections import Counter
    from contextlib import closing

    from research_cases import cases
    from semantic import Context, ask, fixture

    with closing(fixture()) as db:
        ctx = Context("atlas", "analyst")
        gross = ask(db, "gross revenue", ctx)[0][0]
        net = ask(db, "net revenue", ctx)[0][0]
        try:
            ask(db, "revenue", ctx)
        except ValueError:
            pass
        else:
            raise ValueError("Ambiguous metric accepted")
        try:
            ask(db, "net revenue", Context("atlas", "support"))
        except PermissionError:
            pass
        else:
            raise ValueError("Unauthorized metric accepted")
    train = Counter(y for split, _, y in cases() if split == "train")
    majority = train.most_common(1)[0][0]
    target = [y for split, _, y in cases() if split == "test"]
    totals = []
    for trial in json.loads(Path("research-results.json").read_text())["trials"]:
        if [a for a, b in trial["decisions"]] != target:
            raise ValueError("Compiler drift")
        totals.append(sum(a == b for a, b in trial["decisions"]))
    return {
        "test_cases": len(target),
        "constant_label_correct": target.count(majority),
        "recorded_model_correct": totals,
        "gross_usd": gross,
        "net_usd": net,
        "clarification_required": True,
        "support_denied": True,
    }


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2, sort_keys=True, allow_nan=False))
