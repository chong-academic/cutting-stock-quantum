#!/usr/bin/env python3
"""Plot industrial-like side-constrained diagnostics."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path


def median(xs: list[float]) -> float:
    xs = sorted(xs)
    if not xs:
        return 0.0
    m = len(xs) // 2
    return xs[m] if len(xs) % 2 else (xs[m - 1] + xs[m]) / 2


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="results/industrial_like.csv")
    parser.add_argument("--outdir", default="figures_industrial")
    args = parser.parse_args()

    import matplotlib.pyplot as plt

    rows = list(csv.DictReader(Path(args.input).open("r", encoding="utf-8")))
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    by_types: dict[int, list[float]] = defaultdict(list)
    by_types_q: dict[int, list[float]] = defaultdict(list)
    by_types_density: dict[int, list[float]] = defaultdict(list)
    for r in rows:
        t = int(r["types"])
        by_types[t].append(float(r["raw_vs_pattern_log_ratio"]))
        by_types_q[t].append(float(r["q_total_est"]))
        by_types_density[t].append(float(r["useful_density_compatible"]))

    types = sorted(by_types)

    plt.figure(figsize=(6.4, 4.0))
    plt.plot(types, [median(by_types[t]) for t in types], marker="o")
    plt.axhline(0, color="black", linewidth=0.8)
    plt.xlabel("number of item types")
    plt.ylabel("median log(raw / pattern) proxy")
    plt.tight_layout()
    plt.savefig(outdir / "industrial_log_ratio_vs_types.png", dpi=200)
    plt.close()

    plt.figure(figsize=(6.4, 4.0))
    plt.plot(types, [median(by_types_q[t]) for t in types], marker="o")
    plt.xlabel("number of item types")
    plt.ylabel("median logical qubit estimate")
    plt.tight_layout()
    plt.savefig(outdir / "industrial_qubits_vs_types.png", dpi=200)
    plt.close()

    plt.figure(figsize=(6.4, 4.0))
    plt.plot(types, [median(by_types_density[t]) for t in types], marker="o")
    plt.yscale("log")
    plt.xlabel("number of item types")
    plt.ylabel("median useful density among compatible patterns")
    plt.tight_layout()
    plt.savefig(outdir / "industrial_useful_density_vs_types.png", dpi=200)
    plt.close()

    print(f"wrote figures to {outdir}")


if __name__ == "__main__":
    main()
