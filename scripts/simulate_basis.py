#!/usr/bin/env python3
"""Basis-ratio simulation for pattern-basis cutting stock quantum search.

The script enumerates feasible cutting patterns for small 1D cutting
stock instances and compares raw item-to-bin assignment size against
pattern-multiset basis size.  It is intentionally dependency-free and
outputs CSV for later plotting.
"""

from __future__ import annotations

import argparse
import csv
import itertools
import math
import random
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Instance:
    capacity: int
    lengths: tuple[int, ...]
    demands: tuple[int, ...]

    @property
    def total_items(self) -> int:
        return sum(self.demands)

    @property
    def type_count(self) -> int:
        return len(self.lengths)


def enumerate_patterns(capacity: int, lengths: tuple[int, ...]) -> list[tuple[int, ...]]:
    """Enumerate all non-empty feasible patterns."""

    bounds = [capacity // w for w in lengths]
    patterns: list[tuple[int, ...]] = []
    for p in itertools.product(*(range(b + 1) for b in bounds)):
        if not any(p):
            continue
        if sum(w * x for w, x in zip(lengths, p)) <= capacity:
            patterns.append(tuple(p))
    return patterns


def high_fill_count(
    patterns: list[tuple[int, ...]],
    lengths: tuple[int, ...],
    capacity: int,
    slack: int,
) -> int:
    return sum(
        1
        for p in patterns
        if sum(w * x for w, x in zip(lengths, p)) >= capacity - slack
    )


def reduced_cost_count(
    patterns: list[tuple[int, ...]],
    duals: tuple[float, ...],
    threshold: float = 1.0,
) -> int:
    return sum(1 for p in patterns if sum(y * x for y, x in zip(duals, p)) > threshold)


def covers_demand(pattern_tuple: tuple[tuple[int, ...], ...], demands: tuple[int, ...]) -> bool:
    totals = [0] * len(demands)
    for p in pattern_tuple:
        for i, x in enumerate(p):
            totals[i] += x
    return all(t >= d for t, d in zip(totals, demands))


def count_ordered_tuple_success(
    patterns: list[tuple[int, ...]],
    demands: tuple[int, ...],
    bins: int,
    max_product: int,
) -> tuple[int | None, int]:
    """Count successful ordered pattern tuples if feasible at this size.

    Returns (success_count_or_none, total_space).  None means the product
    exceeded max_product and was skipped.
    """

    total_space = len(patterns) ** bins
    if total_space > max_product:
        return None, total_space
    success = 0
    for tup in itertools.product(patterns, repeat=bins):
        if covers_demand(tup, demands):
            success += 1
    return success, total_space


def count_unordered_multiset_success(
    patterns: list[tuple[int, ...]],
    demands: tuple[int, ...],
    bins: int,
    max_product: int,
) -> tuple[int | None, int]:
    """Count successful unordered multisets of patterns."""

    total_space = math.comb(len(patterns) + bins - 1, bins)
    if total_space > max_product:
        return None, total_space
    success = 0
    for indices in itertools.combinations_with_replacement(range(len(patterns)), bins):
        tup = tuple(patterns[i] for i in indices)
        if covers_demand(tup, demands):
            success += 1
    return success, total_space


def expanded_items(inst: Instance) -> tuple[int, ...]:
    items: list[int] = []
    for length, demand in zip(inst.lengths, inst.demands):
        items.extend([length] * demand)
    return tuple(items)


def count_raw_assignment_success(
    inst: Instance,
    bins: int,
    max_product: int,
) -> tuple[int | None, int]:
    """Count item-to-bin assignments satisfying capacity.

    Items are treated as distinguishable copies.  This is the natural raw
    assignment baseline for a direct item-to-bin encoding.
    """

    items = expanded_items(inst)
    total_space = bins ** len(items)
    if total_space > max_product:
        return None, total_space
    success = 0
    for assignment in itertools.product(range(bins), repeat=len(items)):
        loads = [0] * bins
        ok = True
        for item_idx, bin_idx in enumerate(assignment):
            loads[bin_idx] += items[item_idx]
            if loads[bin_idx] > inst.capacity:
                ok = False
                break
        if ok:
            success += 1
    return success, total_space


def random_instance(rng: random.Random, capacity: int, types: int, demand_min: int, demand_max: int) -> Instance:
    lengths = tuple(sorted(rng.sample(range(1, capacity), types)))
    demands = tuple(rng.randint(demand_min, demand_max) for _ in range(types))
    return Instance(capacity=capacity, lengths=lengths, demands=demands)


def suggested_bin_bound(inst: Instance) -> int:
    total_length = sum(w * d for w, d in zip(inst.lengths, inst.demands))
    return max(1, math.ceil(total_length / inst.capacity))


def safe_float_sqrt_ratio(numerator: int, denominator: int | None) -> float | None:
    if denominator is None or denominator <= 0:
        return None
    return math.sqrt(numerator / denominator)


def run(args: argparse.Namespace) -> None:
    rng = random.Random(args.seed)
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    rows: list[dict[str, object]] = []
    for capacity in args.capacities:
        for types in args.types:
            for idx in range(args.instances):
                inst = random_instance(rng, capacity, types, args.demand_min, args.demand_max)
                patterns = enumerate_patterns(inst.capacity, inst.lengths)
                bins = suggested_bin_bound(inst) + args.extra_bins
                raw_space = bins ** inst.total_items
                pattern_space = len(patterns) ** bins
                hi = high_fill_count(patterns, inst.lengths, inst.capacity, args.slack)
                duals = tuple(rng.random() for _ in range(types))
                rc = reduced_cost_count(patterns, duals)
                ordered_success_count, exact_ordered_space = count_ordered_tuple_success(
                    patterns, inst.demands, bins, args.max_product
                )
                unordered_success_count, exact_unordered_space = count_unordered_multiset_success(
                    patterns, inst.demands, bins, args.max_product
                )
                raw_success_count, exact_raw_space = count_raw_assignment_success(
                    inst, bins, args.max_raw_product
                )

                raw_rounds_single = safe_float_sqrt_ratio(raw_space, 1 if ordered_success_count else None)
                raw_rounds_fair = safe_float_sqrt_ratio(exact_raw_space, raw_success_count)
                ordered_rounds = safe_float_sqrt_ratio(exact_ordered_space, ordered_success_count)
                unordered_rounds = safe_float_sqrt_ratio(exact_unordered_space, unordered_success_count)

                ordered_improvement = None
                if raw_rounds_single is not None and ordered_rounds is not None and ordered_rounds > 0:
                    ordered_improvement = raw_rounds_single / ordered_rounds

                fair_ordered_improvement = None
                if raw_rounds_fair is not None and ordered_rounds is not None and ordered_rounds > 0:
                    fair_ordered_improvement = raw_rounds_fair / ordered_rounds

                fair_unordered_improvement = None
                if raw_rounds_fair is not None and unordered_rounds is not None and unordered_rounds > 0:
                    fair_unordered_improvement = raw_rounds_fair / unordered_rounds

                rows.append(
                    {
                        "capacity": capacity,
                        "types": types,
                        "instance": idx,
                        "lengths": " ".join(map(str, inst.lengths)),
                        "demands": " ".join(map(str, inst.demands)),
                        "total_items": inst.total_items,
                        "bins": bins,
                        "pattern_count": len(patterns),
                        "high_fill_count": hi,
                        "reduced_cost_count": rc,
                        "raw_space": raw_space,
                        "exact_raw_space": exact_raw_space,
                        "raw_success_count": "" if raw_success_count is None else raw_success_count,
                        "pattern_ordered_space": pattern_space,
                        "exact_pattern_ordered_space": exact_ordered_space,
                        "pattern_ordered_success_count": "" if ordered_success_count is None else ordered_success_count,
                        "pattern_unordered_space": exact_unordered_space,
                        "pattern_unordered_success_count": "" if unordered_success_count is None else unordered_success_count,
                        "raw_rounds_single_solution": "" if raw_rounds_single is None else raw_rounds_single,
                        "raw_rounds_fair": "" if raw_rounds_fair is None else raw_rounds_fair,
                        "pattern_ordered_rounds": "" if ordered_rounds is None else ordered_rounds,
                        "pattern_unordered_rounds": "" if unordered_rounds is None else unordered_rounds,
                        "round_improvement_est": "" if ordered_improvement is None else ordered_improvement,
                        "fair_ordered_improvement": "" if fair_ordered_improvement is None else fair_ordered_improvement,
                        "fair_unordered_improvement": "" if fair_unordered_improvement is None else fair_unordered_improvement,
                        "ordered_count_skipped": ordered_success_count is None,
                        "unordered_count_skipped": unordered_success_count is None,
                        "raw_count_skipped": raw_success_count is None,
                    }
                )

    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"wrote {len(rows)} rows to {out_path}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="results/basis_ratio.csv")
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--capacities", type=int, nargs="+", default=[20, 30])
    parser.add_argument("--types", type=int, nargs="+", default=[3, 4, 5])
    parser.add_argument("--instances", type=int, default=5)
    parser.add_argument("--demand-min", type=int, default=2)
    parser.add_argument("--demand-max", type=int, default=5)
    parser.add_argument("--extra-bins", type=int, default=1)
    parser.add_argument("--slack", type=int, default=2)
    parser.add_argument("--max-product", type=int, default=500000)
    parser.add_argument("--max-raw-product", type=int, default=2000000)
    return parser.parse_args()


if __name__ == "__main__":
    run(parse_args())
