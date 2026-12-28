"""Generate labeled input pairs from the real compiler, without a database connection."""

import json
from itertools import product

from semantic import METRICS, Context, compile_query


def cases():
    for i, prefix in enumerate(("", "show ", "what is ")):
        for role, group, region, metric in product(
            ("support", "analyst"),
            ("", " by region"),
            ("", " in east", " in west"),
            [*METRICS, "revenue"],
        ):
            q = prefix + metric + group + region
            try:
                sql, _ = compile_query(q, Context("atlas", role))
                label = next(
                    m for m, expression in METRICS.items() if expression in sql
                )
            except ValueError:
                label = "clarify"
            except PermissionError:
                label = "deny"
            yield [("train", "dev", "test")[i], role + " " + q, label]


if __name__ == "__main__":
    print(json.dumps(list(cases())))
