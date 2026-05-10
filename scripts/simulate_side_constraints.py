#!/usr/bin/env python3
"""Monte Carlo diagnostics for side-constrained pattern states.

This script estimates pattern-state densities for larger type counts
where exact enumeration is not useful.  It samples candidate pattern
vectors from the coordinate box and measures feasibility, compatibility,
high-fill density, and score-marked density.
"""

from __future__ import annotations

import argparse
import csv
import math
import random
from pathlib import Path


def random_lengths(rng: random.Random, capacity: int, types: int) -> tuple[int, ...]:
    # Use repeated-ish industrial-type lengths rather than uniformly tiny values.
    lo = max(1, capacity // 10)
    hi = max(lo + 1, capacity - 1)
    return tuple(sorted(rng.randint(lo, hi) for _ in range(types)))


def random_incompatibilities(
    rng: random.Random,
    types: int,
    edge_prob: float,
) -> set[tuple[int, int]]:
    edges: set[tuple[int, int]] = set()
    for i in range(types):
        for j in range(i + 1, types):
            if rng.random() < edge_prob:
                edges.add((i, j))
    return edges


def sample_pattern(rng: random.Random, capacity: int, lengths: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(rng.randint(0, capacity // w) for w in lengths)


def is_feasible(pattern: tuple[int, ...], lengths: tuple[int, ...], capacity: int) -> bool:
    return any(pattern) and sum(w * x for w, x in zip(lengths, pattern)) <= capacity


def is_compatible(pattern: tuple[int, ...], edges: set[tuple[int, int]]) -> bool:
    return all(pattern[i] == 0 or pattern[j] == 0 for i, j in edges)


def run(args: argparse.Namespace) -> None:
    rng = random.Random(args.seed)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)

    rows: list[dict[str, object]] = []
    for capacity in args.capacities:
        for types in args.types:
            for edge_prob in args.edge_probs:
                for instance in range(args.instances):
                    lengths = random_lengths(rng, capacity, types)
                    edges = random_incompatibilities(rng, types, edge_prob)
                    duals = tuple(rng.random() for _ in range(types))
                    box_size = math.prod((capacity // w) + 1 for w in lengths)
                    feasible = 0
                    compatible = 0
                    high_fill = 0
                    marked = 0
                    total_fill = 0
                    for _ in range(args.samples):
                        p = sample_pattern(rng, capacity, lengths)
                        fill = sum(w * x for w, x in zip(lengths, p))
                        if is_feasible(p, lengths, capacity):
                            feasible += 1
                            total_fill += fill
                            if fill >= capacity - args.slack:
                                high_fill += 1
                            if is_compatible(p, edges):
                                compatible += 1
                                if sum(y * x for y, x in zip(duals, p)) > args.score_threshold:
                                    marked += 1
                    feasible_density = feasible / args.samples
                    compatible_density = compatible / args.samples
                    high_fill_density = high_fill / feasible if feasible else 0.0
                    marked_density = marked / compatible if compatible else 0.0
                    avg_fill = total_fill / feasible if feasible else 0.0
                    rows.append(
                        {
                            "capacity": capacity,
                            "types": types,
                            "edge_prob": edge_prob,
                            "instance": instance,
                            "lengths": " ".join(map(str, lengths)),
                            "incompat_edges": len(edges),
                            "box_size": box_size,
                            "samples": args.samples,
                            "feasible_density": feasible_density,
                            "compatible_density": compatible_density,
                            "high_fill_density": high_fill_density,
                            "marked_density_given_compatible": marked_density,
                            "avg_fill_given_feasible": avg_fill,
                            "estimated_feasible_patterns": feasible_density * box_size,
                            "estimated_compatible_patterns": compatible_density * box_size,
                        }
                    )

    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {len(rows)} rows to {out}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="results/side_constraints.csv")
    parser.add_argument("--seed", type=int, default=11)
    parser.add_argument("--capacities", type=int, nargs="+", default=[50, 100])
    parser.add_argument("--types", type=int, nargs="+", default=[5, 10, 15, 20])
    parser.add_argument("--edge-probs", type=float, nargs="+", default=[0.0, 0.05, 0.1, 0.2])
    parser.add_argument("--instances", type=int, default=5)
    parser.add_argument("--samples", type=int, default=20000)
    parser.add_argument("--slack", type=int, default=3)
    parser.add_argument("--score-threshold", type=float, default=1.0)
    return parser.parse_args()


if __name__ == "__main__":
    run(parse_args())
