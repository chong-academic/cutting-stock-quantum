#!/usr/bin/env python3
"""Tiny statevector simulation of a pattern-state oracle and Grover step.

The script represents the feasible pattern basis directly.  It applies a
phase oracle to marked high-fill patterns and the usual reflection about
the uniform pattern state.  This is a circuit-level schedule in the
logical pattern basis, not a hardware transpilation.
"""

from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path


def enumerate_patterns(capacity: int, lengths: list[int]) -> list[tuple[int, ...]]:
    import itertools

    bounds = [capacity // w for w in lengths]
    patterns = []
    for p in itertools.product(*(range(b + 1) for b in bounds)):
        if any(p) and sum(w * x for w, x in zip(lengths, p)) <= capacity:
            patterns.append(tuple(p))
    return patterns


def matvec_reflect_uniform(state: list[float]) -> list[float]:
    avg = sum(state) / len(state)
    return [2 * avg - x for x in state]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="results/statevector_oracle_demo.csv")
    parser.add_argument("--capacity", type=int, default=10)
    parser.add_argument("--lengths", type=int, nargs="+", default=[4, 7, 9])
    parser.add_argument("--slack", type=int, default=1)
    parser.add_argument("--iterations", type=int, default=8)
    args = parser.parse_args()

    patterns = enumerate_patterns(args.capacity, args.lengths)
    marked = {
        idx
        for idx, p in enumerate(patterns)
        if sum(w * x for w, x in zip(args.lengths, p)) >= args.capacity - args.slack
    }
    amp = 1 / math.sqrt(len(patterns))
    state = [amp] * len(patterns)

    rows = []
    for it in range(args.iterations + 1):
        prob = sum(state[i] * state[i] for i in marked)
        rows.append(
            {
                "iteration": it,
                "success_probability": prob,
                "patterns": len(patterns),
                "marked": len(marked),
                "marked_patterns": ";".join(str(patterns[i]) for i in sorted(marked)),
            }
        )
        # Phase oracle.
        for i in marked:
            state[i] *= -1
        # Diffusion/reflection.
        state = matvec_reflect_uniform(state)

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"patterns={len(patterns)}, marked={len(marked)}, wrote {out}")


if __name__ == "__main__":
    main()
