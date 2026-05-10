#!/usr/bin/env python3
"""Greedy column-generation style baseline for OR-Library binpack1.

This is not a full Gilmore-Gomory implementation.  It provides a
reproducible classical baseline diagnostic:

1. Parse OR-Library binpack1.
2. Aggregate equal item sizes into types.
3. Generate a set of high-fill patterns using a deterministic greedy
   pricing proxy.
4. Greedily cover demands with the generated pattern pool.

The output is intended to show how many patterns a simple classical
pattern-generation loop needs, not to compete with branch-price-and-cut.
"""

from __future__ import annotations

import argparse
import csv
import math
from collections import Counter
from pathlib import Path

from orlib_binpack_diagnostics import load_text, parse_binpack1


def greedy_pattern(capacity: int, lengths: tuple[int, ...], scores: list[float]) -> tuple[int, ...]:
    remaining = capacity
    pattern = [0] * len(lengths)
    order = sorted(range(len(lengths)), key=lambda i: (scores[i] / lengths[i], scores[i]), reverse=True)
    for i in order:
        if lengths[i] <= 0:
            continue
        count = remaining // lengths[i]
        if count > 0:
            pattern[i] = count
            remaining -= count * lengths[i]
    return tuple(pattern)


def high_fill_single_type_patterns(capacity: int, lengths: tuple[int, ...]) -> set[tuple[int, ...]]:
    patterns: set[tuple[int, ...]] = set()
    for i, w in enumerate(lengths):
        p = [0] * len(lengths)
        p[i] = capacity // w
        if p[i] > 0:
            patterns.add(tuple(p))
    return patterns


def generate_pattern_pool(
    capacity: int,
    lengths: tuple[int, ...],
    demands: tuple[int, ...],
    iterations: int,
) -> set[tuple[int, ...]]:
    pool = high_fill_single_type_patterns(capacity, lengths)
    residual = [float(d) for d in demands]
    for t in range(iterations):
        # Demand-weighted scores with mild aging to diversify.
        scores = [residual[i] + 0.05 * ((t + i) % 7) for i in range(len(lengths))]
        p = greedy_pattern(capacity, lengths, scores)
        if any(p):
            pool.add(p)
            # Pretend this column is used once to update residual pressure.
            for i, x in enumerate(p):
                residual[i] = max(0.0, residual[i] - x)
        if all(v == 0 for v in residual):
            residual = [float(d) / (1 + t) for d in demands]
    return pool


def greedy_cover(pool: set[tuple[int, ...]], demands: tuple[int, ...]) -> tuple[int, bool]:
    remaining = list(demands)
    used = 0
    pool_list = list(pool)
    while any(v > 0 for v in remaining) and used < 10_000:
        best = None
        best_score = -1
        for p in pool_list:
            score = sum(min(remaining[i], p[i]) for i in range(len(remaining)))
            if score > best_score:
                best_score = score
                best = p
        if best is None or best_score <= 0:
            return used, False
        for i, x in enumerate(best):
            remaining[i] = max(0, remaining[i] - x)
        used += 1
    return used, all(v <= 0 for v in remaining)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="benchmark_examples/binpack1.txt")
    parser.add_argument("--output", default="results/orlib_greedy_pricing_baseline.csv")
    parser.add_argument("--iterations", type=int, default=200)
    args = parser.parse_args()

    text = load_text(Path(args.input))
    rows = []
    for inst in parse_binpack1(text):
        lengths = inst["lengths"]
        demands = inst["demands"]
        capacity = int(inst["capacity"])
        pool = generate_pattern_pool(capacity, lengths, demands, args.iterations)
        used_bins, success = greedy_cover(pool, demands)
        rows.append(
            {
                "name": inst["name"],
                "capacity": capacity,
                "items": inst["item_count"],
                "types": len(lengths),
                "best_bins": inst["best_bins"],
                "pool_size": len(pool),
                "greedy_bins": used_bins,
                "greedy_success": success,
                "gap_to_best": "" if not success else used_bins - int(inst["best_bins"]),
            }
        )

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {len(rows)} rows to {out}")


if __name__ == "__main__":
    main()
