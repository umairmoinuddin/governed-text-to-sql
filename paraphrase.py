"""Test unfamiliar phrasing without adding vocabulary or fitting on the test set."""

import json
import sys
from pathlib import Path

from research_cases import cases


def rows():
    for split, text, label in cases():
        if split != "test":
            yield [split, text, label]
            continue
        role, query = text.split(" what is ")
        for prompt in (
            "please calculate {}",
            "{} please",
            "can you fetch {} for me",
            "give me {} today",
        ):
            yield ["test", role + " " + prompt.format(query), label]


def experiment():
    sys.path.insert(
        0,
        str(
            Path(__file__).resolve().parents[1]
            / "applied-ai-evaluation-platform"
            / "acceleration"
        ),
    )
    from neural import encode, fit, study

    data, labels, vocab = encode(list(rows()))
    x, y = data["test"]
    trials = []
    for seed in [11, 29, 47]:
        model = fit(data, labels, vocab, 0.002, seed)
        pred = model(x)[0].argmax(1)
        deny = y == labels.index("deny")
        trials.append(
            {
                "seed": seed,
                "n": len(y),
                "correct": int((pred == y).sum()),
                "denials": int(deny.sum()),
                "missed_denials": int((pred[deny] != y[deny]).sum()),
                "steering": study(model, data, labels),
            }
        )
    return trials


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2))
