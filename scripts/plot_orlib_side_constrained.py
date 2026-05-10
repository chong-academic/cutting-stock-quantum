#!/usr/bin/env python3
"""Plot OR-Library ordinary vs side-constrained diagnostics."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ordinary", default="results/orlib_binpack1_diagnostics.csv")
    parser.add_argument("--side", default="results/orlib_side_constrained_diagnostics.csv")
    parser.add_argument("--outdir", default="figures_orlib")
    args = parser.parse_args()

    import matplotlib.pyplot as plt

    ordinary = list(csv.DictReader(Path(args.ordinary).open("r", encoding="utf-8")))
    side = list(csv.DictReader(Path(args.side).open("r", encoding="utf-8")))
    side_by_name = {r["name"]: r for r in side}
    names = [r["name"] for r in ordinary if r["name"] in side_by_name]
    ordinary_vals = [float(r["log_raw_over_pattern"]) for r in ordinary if r["name"] in side_by_name]
    side_vals = [float(side_by_name[name]["log_raw_over_compatible"]) for name in names]

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    xs = range(len(names))
    plt.figure(figsize=(8.0, 4.0))
    plt.plot(xs, ordinary_vals, marker="o", label="ordinary pattern tuple proxy")
    plt.plot(xs, side_vals, marker="s", label="side-constrained compatible proxy")
    plt.axhline(0, color="black", linewidth=0.8)
    plt.xticks(xs, names, rotation=60, ha="right", fontsize=7)
    plt.ylabel("log(raw / pattern proxy)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(outdir / "orlib_ordinary_vs_side.png", dpi=200)
    plt.close()

    plt.figure(figsize=(8.0, 4.0))
    useful = [float(side_by_name[name]["useful_density"]) for name in names]
    plt.bar(xs, useful)
    plt.xticks(xs, names, rotation=60, ha="right", fontsize=7)
    plt.ylabel("useful density among compatible patterns")
    plt.tight_layout()
    plt.savefig(outdir / "orlib_side_useful_density.png", dpi=200)
    plt.close()

    print(f"wrote figures to {outdir}")


if __name__ == "__main__":
    main()
