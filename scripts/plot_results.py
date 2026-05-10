#!/usr/bin/env python3
"""Plot basis-ratio simulation results."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path


def parse_float(value: str) -> float | None:
    if value == "":
        return None
    try:
        return float(value)
    except ValueError:
        return None


def median(values: list[float]) -> float:
    values = sorted(values)
    if not values:
        return 0.0
    mid = len(values) // 2
    if len(values) % 2:
        return values[mid]
    return (values[mid - 1] + values[mid]) / 2


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="results/basis_ratio_grid.csv")
    parser.add_argument("--outdir", default="figures")
    args = parser.parse_args()

    import matplotlib.pyplot as plt

    rows: list[dict[str, str]]
    with Path(args.input).open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    finite = []
    for r in rows:
        imp = parse_float(r.get("round_improvement_est", ""))
        if imp is not None:
            finite.append((imp, int(r["capacity"]), int(r["types"]), r))

    fair_unordered = []
    for r in rows:
        imp = parse_float(r.get("fair_unordered_improvement", ""))
        if imp is not None:
            fair_unordered.append((imp, int(r["capacity"]), int(r["types"]), r))

    # Figure 1: scatter of pattern count vs raw basis size.
    xs = []
    ys = []
    colors = []
    for _, _, _, r in finite:
        xs.append(float(r["raw_space"]))
        ys.append(float(r.get("pattern_ordered_space", r.get("pattern_tuple_space", "0"))))
        colors.append(int(r["types"]))

    plt.figure(figsize=(6.2, 4.2))
    scatter = plt.scatter(xs, ys, c=colors, cmap="viridis", alpha=0.75)
    plt.xscale("log")
    plt.yscale("log")
    plt.xlabel("raw item-to-bin assignment space")
    plt.ylabel("pattern tuple basis size")
    cbar = plt.colorbar(scatter)
    cbar.set_label("number of item types")
    plt.tight_layout()
    plt.savefig(outdir / "basis_space_scatter.png", dpi=200)
    plt.close()

    # Figure 1b: fair unordered improvement when available.
    if fair_unordered:
        raw_rounds = [float(r["raw_rounds_fair"]) for _, _, _, r in fair_unordered]
        unordered_rounds = [float(r["pattern_unordered_rounds"]) for _, _, _, r in fair_unordered]
        color2 = [typ for _, _, typ, _ in fair_unordered]
        plt.figure(figsize=(6.2, 4.2))
        scatter = plt.scatter(raw_rounds, unordered_rounds, c=color2, cmap="plasma", alpha=0.75)
        plt.xscale("log")
        plt.yscale("log")
        plt.xlabel("raw rounds with exact marked count")
        plt.ylabel("unordered pattern multiset rounds")
        cbar = plt.colorbar(scatter)
        cbar.set_label("number of item types")
        plt.tight_layout()
        plt.savefig(outdir / "fair_unordered_rounds.png", dpi=200)
        plt.close()

    # Figure 2: median improvement by capacity/type count.
    grouped: dict[tuple[int, int], list[float]] = defaultdict(list)
    for imp, cap, typ, _ in finite:
        grouped[(cap, typ)].append(imp)

    labels = []
    meds = []
    for key in sorted(grouped):
        labels.append(f"C{key[0]}-d{key[1]}")
        meds.append(median(grouped[key]))

    plt.figure(figsize=(7.0, 4.2))
    plt.bar(range(len(labels)), meds)
    plt.yscale("log")
    plt.ylabel("median round improvement estimate")
    plt.xticks(range(len(labels)), labels, rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(outdir / "median_improvement_by_group.png", dpi=200)
    plt.close()

    # Figure 3: top improvements.
    finite.sort(key=lambda x: x[0], reverse=True)
    top = finite[:15]
    top_labels = [f"{r['capacity']}/{r['types']} #{r['instance']}" for _, _, _, r in top]
    top_vals = [imp for imp, _, _, _ in top]
    plt.figure(figsize=(7.0, 4.4))
    plt.bar(range(len(top_vals)), top_vals)
    plt.yscale("log")
    plt.ylabel("round improvement estimate")
    plt.xticks(range(len(top_vals)), top_labels, rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(outdir / "top_improvements.png", dpi=200)
    plt.close()

    if fair_unordered:
        fair_unordered.sort(key=lambda x: x[0], reverse=True)
        top = fair_unordered[:15]
        top_labels = [f"{r['capacity']}/{r['types']} #{r['instance']}" for _, _, _, r in top]
        top_vals = [imp for imp, _, _, _ in top]
        plt.figure(figsize=(7.0, 4.4))
        plt.bar(range(len(top_vals)), top_vals)
        plt.yscale("log")
        plt.ylabel("fair unordered improvement estimate")
        plt.xticks(range(len(top_vals)), top_labels, rotation=45, ha="right")
        plt.tight_layout()
        plt.savefig(outdir / "top_fair_unordered_improvements.png", dpi=200)
        plt.close()

    print(f"wrote figures to {outdir}")


if __name__ == "__main__":
    main()
