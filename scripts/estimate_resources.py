#!/usr/bin/env python3
"""Simple logical-resource estimates for pattern-state oracles."""

from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path


def ceil_log2(x: int) -> int:
    if x <= 1:
        return 1
    return math.ceil(math.log2(x))


def estimate(capacity: int, lengths: list[int], incompat_edges: int, score_bits: int) -> dict[str, int]:
    q_p = sum(ceil_log2(capacity // w + 1) for w in lengths)
    q_w = ceil_log2(capacity + 1)
    q_y = score_bits + ceil_log2(len(lengths) + 1) + ceil_log2(capacity + 1)
    q_flags = len(lengths) + incompat_edges + 4
    q_total = q_p + q_w + q_y + q_flags
    # Conservative schoolbook reversible arithmetic proxy.
    oracle_gates = len(lengths) * (q_w * q_w + q_y * q_y) + incompat_edges
    t_count_proxy = 7 * oracle_gates
    return {
        "capacity": capacity,
        "types": len(lengths),
        "lengths": " ".join(map(str, lengths)),
        "incompat_edges": incompat_edges,
        "score_bits": score_bits,
        "q_pattern": q_p,
        "q_capacity": q_w,
        "q_score": q_y,
        "q_flags_work": q_flags,
        "q_total_est": q_total,
        "oracle_gate_proxy": oracle_gates,
        "t_count_proxy": t_count_proxy,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="results/resource_estimates.csv")
    parser.add_argument("--score-bits", type=int, default=16)
    args = parser.parse_args()

    cases = [
        (10, [4, 7, 9], 1),
        (30, [12, 14, 17], 2),
        (50, [7, 10, 25, 31, 34], 2),
        (100, [12, 18, 27, 35, 44, 63, 72, 80, 88, 95], 5),
        (100, [10, 14, 19, 23, 31, 39, 46, 52, 60, 67, 73, 81, 89, 94, 97], 15),
        (200, [20, 27, 35, 44, 51, 59, 68, 73, 81, 88, 94, 103, 111, 125, 139, 151, 163, 177, 188, 197], 30),
    ]

    rows = [estimate(c, lengths, edges, args.score_bits) for c, lengths, edges in cases]
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {len(rows)} rows to {out}")


if __name__ == "__main__":
    main()
