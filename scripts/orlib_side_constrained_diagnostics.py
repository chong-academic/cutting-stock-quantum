#!/usr/bin/env python3
"""Side-constrained diagnostics for OR-Library binpack1 instances.

We add deterministic synthetic side constraints to public u120 instances
by grouping item types into material families according to their lengths.
The constraints are not part of the original OR-Library instances; they
are a reproducible extension designed to test the paper's target regime:
side-constrained pattern-state search.
"""

from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path

from orlib_binpack_diagnostics import estimate_patterns, estimate_qubits, load_text, parse_binpack1


def family_labels(lengths: tuple[int, ...], family_width: int) -> list[int]:
    return [w // family_width for w in lengths]


def enumerate_compatible_patterns(
    capacity: int,
    lengths: tuple[int, ...],
    labels: list[int],
    max_families: int,
    reusable_leftovers: set[int],
) -> tuple[int, int, int]:
    """Return (feasible, compatible, useful) pattern counts.

    compatible: at most max_families distinct families in a pattern.
    useful: compatible and leftover is in reusable_leftovers.
    """

    bounds = [capacity // w for w in lengths]
    feasible = 0
    compatible = 0
    useful = 0

    def rec(i: int, used: int, families: set[int], leftover: int) -> None:
        nonlocal feasible, compatible, useful
        if i == len(lengths):
            if used == 0:
                return
            if used <= capacity:
                feasible += 1
                if len(families) <= max_families:
                    compatible += 1
                    if capacity - used in reusable_leftovers:
                        useful += 1
            return
        w = lengths[i]
        for count in range(bounds[i] + 1):
            nxt = used + count * w
            if nxt > capacity:
                break
            new_families = families
            if count > 0:
                new_families = set(families)
                new_families.add(labels[i])
            # Prune once family count already exceeds the limit.
            if len(new_families) > max_families:
                continue
            rec(i + 1, nxt, new_families, capacity - nxt)

    rec(0, 0, set(), capacity)
    return feasible, compatible, useful


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="benchmark_examples/binpack1.txt")
    parser.add_argument("--output", default="results/orlib_side_constrained_diagnostics.csv")
    parser.add_argument("--family-width", type=int, default=10)
    parser.add_argument("--max-families", type=int, default=1)
    parser.add_argument("--leftovers", type=int, nargs="+", default=[0, 5, 10, 15, 20])
    parser.add_argument("--score-bits", type=int, default=16)
    args = parser.parse_args()

    text = load_text(Path(args.input))
    rows = []
    for inst in parse_binpack1(text):
        lengths = inst["lengths"]
        labels = family_labels(lengths, args.family_width)
        feasible, compatible, useful = enumerate_compatible_patterns(
            int(inst["capacity"]),
            lengths,
            labels,
            args.max_families,
            set(args.leftovers),
        )
        box_size, n_pat = estimate_patterns(int(inst["capacity"]), lengths)
        q_pattern, q_total = estimate_qubits(int(inst["capacity"]), lengths, args.score_bits)
        raw_log_space = int(inst["item_count"]) * math.log(int(inst["best_bins"]))
        compatible_log_proxy = int(inst["best_bins"]) * math.log(max(1, compatible))
        useful_density = useful / compatible if compatible else 0.0
        balanced_proximity = math.sqrt(float(n_pat) * max(1.0, float(useful))) / max(1.0, float(compatible))
        rows.append(
            {
                "name": inst["name"],
                "capacity": inst["capacity"],
                "items": inst["item_count"],
                "types": len(lengths),
                "best_bins": inst["best_bins"],
                "family_width": args.family_width,
                "max_families": args.max_families,
                "feasible_patterns": feasible,
                "ordinary_feasible_patterns": n_pat,
                "compatible_patterns": compatible,
                "useful_patterns": useful,
                "useful_density": useful_density,
                "q_total_est": q_total,
                "raw_log_space": raw_log_space,
                "compatible_log_proxy": compatible_log_proxy,
                "log_raw_over_compatible": raw_log_space - compatible_log_proxy,
                "balanced_proximity": balanced_proximity,
                "lengths": " ".join(map(str, lengths)),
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
