#!/usr/bin/env python3
"""OR-Library binpack1 diagnostics for pattern-state search.

The script downloads (or reads a local copy of) OR-Library's binpack1
instances, compresses equal item lengths into type demands, and reports
pattern-state diagnostics.  For these 120-item instances exact pattern
tuple counting is not attempted; the purpose is public benchmark
connection and resource/density estimates.
"""

from __future__ import annotations

import argparse
import csv
import math
import urllib.request
from collections import Counter
from pathlib import Path


URL = "https://people.brunel.ac.uk/~mastjjb/jeb/orlib/files/binpack1.txt"


def ceil_log2(x: int) -> int:
    return max(1, math.ceil(math.log2(max(2, x))))


def parse_binpack1(text: str) -> list[dict[str, object]]:
    tokens = text.split()
    idx = 0
    n_instances = int(tokens[idx])
    idx += 1
    instances = []
    for _ in range(n_instances):
        name = tokens[idx]
        idx += 1
        capacity = int(tokens[idx])
        item_count = int(tokens[idx + 1])
        best_bins = int(tokens[idx + 2])
        idx += 3
        items = [int(tokens[idx + i]) for i in range(item_count)]
        idx += item_count
        counts = Counter(items)
        lengths = tuple(sorted(counts))
        demands = tuple(counts[w] for w in lengths)
        instances.append(
            {
                "name": name,
                "capacity": capacity,
                "item_count": item_count,
                "best_bins": best_bins,
                "lengths": lengths,
                "demands": demands,
            }
        )
    return instances


def load_text(path: Path | None) -> str:
    if path is not None and path.exists():
        return path.read_text(encoding="utf-8")
    with urllib.request.urlopen(URL, timeout=30) as response:
        return response.read().decode("utf-8")


def estimate_patterns(capacity: int, lengths: tuple[int, ...]) -> tuple[int, int]:
    """Return box size and a DP count of feasible nonempty patterns.

    The DP counts integer vectors p >= 0 with sum w_i p_i <= C.  It is
    pseudo-polynomial in C and d, fine for OR-Library binpack1 C=150.
    """

    box_size = math.prod((capacity // w) + 1 for w in lengths)
    dp = [0] * (capacity + 1)
    dp[0] = 1
    for w in lengths:
        new = [0] * (capacity + 1)
        max_count = capacity // w
        for used in range(capacity + 1):
            if dp[used] == 0:
                continue
            for c in range(max_count + 1):
                nxt = used + c * w
                if nxt <= capacity:
                    new[nxt] += dp[used]
        dp = new
    # Exclude all-zero pattern.
    return box_size, sum(dp) - 1


def estimate_qubits(capacity: int, lengths: tuple[int, ...], score_bits: int) -> tuple[int, int]:
    q_pattern = sum(ceil_log2(capacity // w + 1) for w in lengths)
    q_capacity = ceil_log2(capacity + 1)
    q_score = score_bits + ceil_log2(len(lengths) + 1) + ceil_log2(capacity + 1)
    q_flags = len(lengths) + 4
    return q_pattern, q_pattern + q_capacity + q_score + q_flags


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="")
    parser.add_argument("--cache", default="benchmark_examples/binpack1.txt")
    parser.add_argument("--output", default="results/orlib_binpack1_diagnostics.csv")
    parser.add_argument("--score-bits", type=int, default=16)
    args = parser.parse_args()

    input_path = Path(args.input) if args.input else Path(args.cache)
    text = load_text(input_path)
    cache_path = Path(args.cache)
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    if not cache_path.exists():
        cache_path.write_text(text, encoding="utf-8")

    rows = []
    for inst in parse_binpack1(text):
        lengths = inst["lengths"]
        demands = inst["demands"]
        capacity = int(inst["capacity"])
        box_size, pattern_count = estimate_patterns(capacity, lengths)
        q_pattern, q_total = estimate_qubits(capacity, lengths, args.score_bits)
        raw_log_space = int(inst["item_count"]) * math.log(int(inst["best_bins"]))
        # Ordered pattern tuple proxy based on best known bin count.
        pat_log_space = int(inst["best_bins"]) * math.log(max(1, pattern_count))
        rows.append(
            {
                "name": inst["name"],
                "capacity": capacity,
                "items": inst["item_count"],
                "types": len(lengths),
                "best_bins": inst["best_bins"],
                "pattern_count": pattern_count,
                "box_size": box_size,
                "q_pattern": q_pattern,
                "q_total_est": q_total,
                "raw_log_space": raw_log_space,
                "pattern_log_space": pat_log_space,
                "log_raw_over_pattern": raw_log_space - pat_log_space,
                "lengths": " ".join(map(str, lengths)),
                "demands": " ".join(map(str, demands)),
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
