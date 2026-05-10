#!/usr/bin/env python3
"""Industrial-like side-constrained pattern-state diagnostics.

The generator creates clustered item types and side constraints that mimic
material families or incompatibility groups.  It estimates the density of
useful pattern states under application predicates and compares it with a
raw assignment proxy.
"""

from __future__ import annotations

import argparse
import csv
import math
import random
from pathlib import Path


def ceil_log2(x: int) -> int:
    return max(1, math.ceil(math.log2(max(2, x))))


def clustered_lengths(rng: random.Random, capacity: int, types: int, clusters: int) -> tuple[int, ...]:
    centers = [rng.randint(max(2, capacity // 12), max(3, capacity - capacity // 8)) for _ in range(clusters)]
    lengths = []
    for i in range(types):
        c = centers[i % clusters]
        jitter = rng.randint(-max(1, capacity // 30), max(1, capacity // 30))
        lengths.append(min(capacity - 1, max(1, c + jitter)))
    return tuple(sorted(lengths))


def family_edges(types: int, families: int, incompatible_prob: float, rng: random.Random) -> set[tuple[int, int]]:
    family = [i % families for i in range(types)]
    edges: set[tuple[int, int]] = set()
    for i in range(types):
        for j in range(i + 1, types):
            # Types from different material families may be incompatible.
            if family[i] != family[j] and rng.random() < incompatible_prob:
                edges.add((i, j))
    return edges


def sample_pattern(rng: random.Random, capacity: int, lengths: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(rng.randint(0, capacity // w) for w in lengths)


def fill(pattern: tuple[int, ...], lengths: tuple[int, ...]) -> int:
    return sum(w * x for w, x in zip(lengths, pattern))


def compatible(pattern: tuple[int, ...], edges: set[tuple[int, int]]) -> bool:
    return all(pattern[i] == 0 or pattern[j] == 0 for i, j in edges)


def run(args: argparse.Namespace) -> None:
    rng = random.Random(args.seed)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, object]] = []

    for capacity in args.capacities:
        for types in args.types:
            for families in args.families:
                for incompat_prob in args.incompat_probs:
                    if families > types:
                        continue
                    for instance in range(args.instances):
                        lengths = clustered_lengths(rng, capacity, types, families)
                        edges = family_edges(types, families, incompat_prob, rng)
                        box_size = math.prod((capacity // w) + 1 for w in lengths)
                        score_bits = args.score_bits
                        q_p = sum(ceil_log2(capacity // w + 1) for w in lengths)
                        q_w = ceil_log2(capacity + 1)
                        q_y = score_bits + ceil_log2(types + 1) + ceil_log2(capacity + 1)
                        q_total = q_p + q_w + q_y + types + len(edges) + 4
                        feasible = 0
                        compatible_count = 0
                        high_fill = 0
                        useful = 0
                        for _ in range(args.samples):
                            p = sample_pattern(rng, capacity, lengths)
                            f = fill(p, lengths)
                            if f == 0 or f > capacity:
                                continue
                            feasible += 1
                            if not compatible(p, edges):
                                continue
                            compatible_count += 1
                            if f >= capacity - args.slack:
                                high_fill += 1
                                # Useful pattern = compatible and high-fill.
                                useful += 1

                        feasible_density = feasible / args.samples
                        compatible_density = compatible_count / args.samples
                        useful_density_box = useful / args.samples
                        useful_density_compatible = useful / compatible_count if compatible_count else 0.0

                        # A raw assignment proxy: assigning R individual items to B bins.
                        # We use R proportional to type count and families, and B as the
                        # volume lower-bound proxy.  This is a scaling diagnostic.
                        demand_per_type = args.demand_per_type
                        total_items = demand_per_type * types
                        avg_length = sum(lengths) / len(lengths)
                        total_length = total_items * avg_length
                        bins = max(1, math.ceil(total_length / capacity) + args.extra_bins)
                        raw_log_space = total_items * math.log(max(2, bins))
                        pat_log_space = max(0.0, math.log(max(1.0, compatible_density * box_size)))
                        # Per-bin pattern-call ratio proxy.
                        raw_vs_pattern_log_ratio = raw_log_space - bins * pat_log_space

                        rows.append(
                            {
                                "capacity": capacity,
                                "types": types,
                                "families": families,
                                "incompat_prob": incompat_prob,
                                "instance": instance,
                                "incompat_edges": len(edges),
                                "box_size": box_size,
                                "samples": args.samples,
                                "feasible_density": feasible_density,
                                "compatible_density": compatible_density,
                                "useful_density_box": useful_density_box,
                                "useful_density_compatible": useful_density_compatible,
                                "estimated_compatible_patterns": compatible_density * box_size,
                                "q_pattern": q_p,
                                "q_total_est": q_total,
                                "bins_proxy": bins,
                                "total_items_proxy": total_items,
                                "raw_vs_pattern_log_ratio": raw_vs_pattern_log_ratio,
                            }
                        )

    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {len(rows)} rows to {out}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="results/industrial_like.csv")
    parser.add_argument("--seed", type=int, default=19)
    parser.add_argument("--capacities", type=int, nargs="+", default=[100, 200, 500])
    parser.add_argument("--types", type=int, nargs="+", default=[10, 20, 30, 50])
    parser.add_argument("--families", type=int, nargs="+", default=[2, 4, 6])
    parser.add_argument("--incompat-probs", type=float, nargs="+", default=[0.0, 0.05, 0.1, 0.2])
    parser.add_argument("--instances", type=int, default=4)
    parser.add_argument("--samples", type=int, default=30000)
    parser.add_argument("--slack", type=int, default=5)
    parser.add_argument("--score-bits", type=int, default=16)
    parser.add_argument("--demand-per-type", type=int, default=8)
    parser.add_argument("--extra-bins", type=int, default=2)
    return parser.parse_args()


if __name__ == "__main__":
    run(parse_args())
