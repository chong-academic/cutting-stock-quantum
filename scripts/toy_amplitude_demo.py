#!/usr/bin/env python3
"""Toy amplitude-amplification demo for pattern states.

This is not a circuit-level simulation.  It simulates the two-dimensional
Grover rotation induced by a marked subset of a finite pattern basis.
The purpose is to show the probability schedule for a tiny cutting-stock
pattern oracle.
"""

from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path


def enumerate_patterns(capacity: int, lengths: list[int]) -> list[tuple[int, ...]]:
    patterns: list[tuple[int, ...]] = []
    bounds = [capacity // w for w in lengths]
    import itertools

    for p in itertools.product(*(range(b + 1) for b in bounds)):
        if any(p) and sum(w * x for w, x in zip(lengths, p)) <= capacity:
            patterns.append(tuple(p))
    return patterns


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="results/toy_amplitude_demo.csv")
    parser.add_argument("--capacity", type=int, default=10)
    parser.add_argument("--lengths", type=int, nargs="+", default=[4, 7, 9])
    parser.add_argument("--slack", type=int, default=1)
    parser.add_argument("--iterations", type=int, default=8)
    args = parser.parse_args()

    patterns = enumerate_patterns(args.capacity, args.lengths)
    marked = [
        p
        for p in patterns
        if sum(w * x for w, x in zip(args.lengths, p)) >= args.capacity - args.slack
    ]
    n = len(patterns)
    m = len(marked)
    theta = math.asin(math.sqrt(m / n))

    rows = []
    for r in range(args.iterations + 1):
        prob = math.sin((2 * r + 1) * theta) ** 2
        rows.append({"iteration": r, "success_probability": prob, "patterns": n, "marked": m})

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"patterns={n}, marked={m}, wrote {out}")


if __name__ == "__main__":
    main()
