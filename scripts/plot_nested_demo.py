#!/usr/bin/env python3
"""Plot nested amplitude amplification demo."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="results/nested_amplification_demo.csv")
    parser.add_argument("--output", default="figures_toy/nested_amplification_demo.png")
    args = parser.parse_args()

    import matplotlib.pyplot as plt

    rows = list(csv.DictReader(Path(args.input).open("r", encoding="utf-8")))
    by_stage: dict[str, list[tuple[int, float]]] = defaultdict(list)
    for r in rows:
        by_stage[r["stage"]].append((int(r["iteration"]), float(r["success_probability"])))

    labels = {
        "direct_box": "direct box search (N=256,m=1)",
        "feasible_stage": "feasible preparation (N=256,f=16)",
        "marked_within_feasible": "marked search inside F (f=16,m=1)",
    }
    plt.figure(figsize=(7.0, 4.0))
    for stage, pts in by_stage.items():
        pts = sorted(pts)
        plt.plot([x for x, _ in pts], [y for _, y in pts], marker="o", label=labels.get(stage, stage))
    plt.ylim(0, 1.05)
    plt.xlabel("Grover iteration")
    plt.ylabel("success probability")
    plt.legend(fontsize=8)
    plt.tight_layout()
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out, dpi=200)
    plt.close()
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
