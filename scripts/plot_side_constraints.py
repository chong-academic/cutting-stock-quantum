#!/usr/bin/env python3
"""Plot side-constrained Monte Carlo diagnostics."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path


def median(xs: list[float]) -> float:
    xs = sorted(xs)
    if not xs:
        return 0.0
    mid = len(xs) // 2
    if len(xs) % 2:
        return xs[mid]
    return (xs[mid - 1] + xs[mid]) / 2


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="results/side_constraints.csv")
    parser.add_argument("--outdir", default="figures_side")
    args = parser.parse_args()

    import matplotlib.pyplot as plt

    with Path(args.input).open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    # Median compatible density by d and edge probability.
    grouped: dict[tuple[int, float], list[float]] = defaultdict(list)
    for r in rows:
        grouped[(int(r["types"]), float(r["edge_prob"]))].append(float(r["compatible_density"]))

    edge_probs = sorted({k[1] for k in grouped})
    types = sorted({k[0] for k in grouped})

    plt.figure(figsize=(6.4, 4.2))
    for ep in edge_probs:
        vals = [median(grouped.get((t, ep), [])) for t in types]
        plt.plot(types, vals, marker="o", label=f"edge p={ep}")
    plt.yscale("log")
    plt.xlabel("number of item types")
    plt.ylabel("median compatible-pattern density")
    plt.legend()
    plt.tight_layout()
    plt.savefig(outdir / "compatible_density_vs_types.png", dpi=200)
    plt.close()

    # Estimated compatible pattern counts.
    grouped_counts: dict[tuple[int, float], list[float]] = defaultdict(list)
    for r in rows:
        grouped_counts[(int(r["types"]), float(r["edge_prob"]))].append(
            float(r["estimated_compatible_patterns"])
        )
    plt.figure(figsize=(6.4, 4.2))
    for ep in edge_probs:
        vals = [median(grouped_counts.get((t, ep), [])) for t in types]
        plt.plot(types, vals, marker="o", label=f"edge p={ep}")
    plt.yscale("log")
    plt.xlabel("number of item types")
    plt.ylabel("estimated compatible pattern count")
    plt.legend()
    plt.tight_layout()
    plt.savefig(outdir / "compatible_count_vs_types.png", dpi=200)
    plt.close()

    print(f"wrote figures to {outdir}")


if __name__ == "__main__":
    main()
