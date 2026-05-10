#!/usr/bin/env python3
"""Nested amplitude amplification toy schedule.

The demo uses an abstract candidate space of size N=256, a feasible set
F of size f=16, and a marked set M of size m=1.  This is exactly the
balanced regime f=sqrt(Nm).  It reports the idealized success
probabilities after stage 1 and stage 2 Grover rotations.
"""

from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path


def grover_prob(total: int, marked: int, iterations: int) -> float:
    theta = math.asin(math.sqrt(marked / total))
    return math.sin((2 * iterations + 1) * theta) ** 2


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="results/nested_amplification_demo.csv")
    parser.add_argument("--N", type=int, default=256)
    parser.add_argument("--f", type=int, default=16)
    parser.add_argument("--m", type=int, default=1)
    parser.add_argument("--max-iterations", type=int, default=12)
    args = parser.parse_args()

    rows = []
    for r in range(args.max_iterations + 1):
        rows.append(
            {
                "stage": "direct_box",
                "iteration": r,
                "success_probability": grover_prob(args.N, args.m, r),
            }
        )
        rows.append(
            {
                "stage": "feasible_stage",
                "iteration": r,
                "success_probability": grover_prob(args.N, args.f, r),
            }
        )
        rows.append(
            {
                "stage": "marked_within_feasible",
                "iteration": r,
                "success_probability": grover_prob(args.f, args.m, r),
            }
        )

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"N={args.N}, f={args.f}, m={args.m}, wrote {out}")


if __name__ == "__main__":
    main()
