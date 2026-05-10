#!/usr/bin/env python3
"""Summarize cutting stock basis-ratio simulation CSV."""

from __future__ import annotations

import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path


def parse_float(value: str) -> float | None:
    if value == "":
        return None
    return float(value)


def is_finite_number(value: str) -> bool:
    parsed = parse_float(value)
    return parsed is not None and math.isfinite(parsed)


def median(values: list[float]) -> float:
    values = sorted(values)
    n = len(values)
    if n == 0:
        return float("nan")
    mid = n // 2
    if n % 2:
        return values[mid]
    return (values[mid - 1] + values[mid]) / 2


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="results/basis_ratio_grid.csv")
    parser.add_argument("--output", default="results/results_summary.md")
    parser.add_argument("--top", type=int, default=15)
    args = parser.parse_args()

    rows: list[dict[str, str]] = []
    with Path(args.input).open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    exact_ordered_rows = [
        r
        for r in rows
        if r["ordered_count_skipped"] == "False" and r["pattern_ordered_success_count"] not in ("", "0")
    ]
    exact_unordered_rows = [
        r
        for r in rows
        if r["unordered_count_skipped"] == "False" and r["pattern_unordered_success_count"] not in ("", "0")
    ]
    fair_rows = [
        r
        for r in exact_ordered_rows
        if r["raw_count_skipped"] == "False" and r["raw_success_count"] not in ("", "0")
    ]

    diagnostic_improvements = [
        (parse_float(r["round_improvement_est"]), r)
        for r in exact_ordered_rows
        if parse_float(r["round_improvement_est"]) is not None
    ]
    diagnostic_improvements = [(x, r) for x, r in diagnostic_improvements if x is not None and math.isfinite(x)]
    diagnostic_improvements.sort(key=lambda item: item[0], reverse=True)

    fair_ordered = [
        (parse_float(r["fair_ordered_improvement"]), r)
        for r in fair_rows
        if parse_float(r["fair_ordered_improvement"]) is not None
    ]
    fair_ordered = [(x, r) for x, r in fair_ordered if x is not None and math.isfinite(x)]
    fair_ordered.sort(key=lambda item: item[0], reverse=True)

    fair_unordered = [
        (parse_float(r["fair_unordered_improvement"]), r)
        for r in rows
        if is_finite_number(r.get("fair_unordered_improvement", ""))
    ]
    fair_unordered.sort(key=lambda item: item[0], reverse=True)

    by_group: dict[tuple[str, str], list[float]] = defaultdict(list)
    skipped_by_group: dict[tuple[str, str], int] = defaultdict(int)
    total_by_group: dict[tuple[str, str], int] = defaultdict(int)
    for r in rows:
        key = (r["capacity"], r["types"])
        total_by_group[key] += 1
        if r["ordered_count_skipped"] == "True":
            skipped_by_group[key] += 1
        imp = parse_float(r.get("fair_unordered_improvement", ""))
        if imp is not None and math.isfinite(imp):
            by_group[key].append(imp)

    lines: list[str] = []
    lines.append("# Cutting Stock Basis-Ratio Simulation Summary")
    lines.append("")
    lines.append(f"Input: `{args.input}`")
    lines.append("")
    lines.append("## Overall")
    lines.append("")
    lines.append(f"- Total instances: {len(rows)}")
    lines.append(f"- Exact ordered pattern-tuple counts available with success: {len(exact_ordered_rows)}")
    lines.append(f"- Exact unordered pattern-multiset counts available with success: {len(exact_unordered_rows)}")
    lines.append(f"- Fair rows with raw assignment success counts: {len(fair_rows)}")
    lines.append(f"- Diagnostic single-solution improvements: {len(diagnostic_improvements)}")
    if diagnostic_improvements:
        vals = [x for x, _ in diagnostic_improvements]
        lines.append(f"- Max diagnostic improvement estimate: {max(vals):.3f}")
        lines.append(f"- Median diagnostic improvement estimate: {median(vals):.3f}")
    if fair_ordered:
        vals = [x for x, _ in fair_ordered]
        lines.append(f"- Max fair ordered improvement estimate: {max(vals):.3f}")
        lines.append(f"- Median fair ordered improvement estimate: {median(vals):.3f}")
    if fair_unordered:
        vals = [x for x, _ in fair_unordered]
        lines.append(f"- Max fair unordered improvement estimate: {max(vals):.3f}")
        lines.append(f"- Median fair unordered improvement estimate: {median(vals):.3f}")
    lines.append("")

    lines.append("## By Capacity and Type Count")
    lines.append("")
    lines.append("| capacity | types | total | ordered skipped | finite fair unordered | median fair unordered | max fair unordered |")
    lines.append("|---:|---:|---:|---:|---:|---:|---:|")
    for key in sorted(total_by_group, key=lambda x: (int(x[0]), int(x[1]))):
        vals = by_group.get(key, [])
        med = median(vals) if vals else float("nan")
        mx = max(vals) if vals else float("nan")
        lines.append(
            f"| {key[0]} | {key[1]} | {total_by_group[key]} | {skipped_by_group[key]} | "
            f"{len(vals)} | {med:.3f} | {mx:.3f} |"
        )
    lines.append("")

    lines.append(f"## Top {args.top} Diagnostic Improvement Instances")
    lines.append("")
    lines.append(
        "| rank | improvement | capacity | types | lengths | demands | total_items | bins | pattern_count | success_count | raw_rounds | pattern_rounds |"
    )
    lines.append("|---:|---:|---:|---:|---|---|---:|---:|---:|---:|---:|---:|")
    for idx, (imp, r) in enumerate(diagnostic_improvements[: args.top], start=1):
        lines.append(
            f"| {idx} | {imp:.3f} | {r['capacity']} | {r['types']} | {r['lengths']} | {r['demands']} | "
            f"{r['total_items']} | {r['bins']} | {r['pattern_count']} | {r['pattern_ordered_success_count']} | "
            f"{float(r['raw_rounds_single_solution']):.3f} | {float(r['pattern_ordered_rounds']):.3f} |"
        )
    lines.append("")

    lines.append(f"## Top {args.top} Fair Unordered Improvement Instances")
    lines.append("")
    lines.append(
        "| rank | improvement | capacity | types | lengths | demands | raw success | unordered success | raw rounds | unordered rounds |"
    )
    lines.append("|---:|---:|---:|---:|---|---|---:|---:|---:|---:|")
    for idx, (imp, r) in enumerate(fair_unordered[: args.top], start=1):
        lines.append(
            f"| {idx} | {imp:.3f} | {r['capacity']} | {r['types']} | {r['lengths']} | {r['demands']} | "
            f"{r['raw_success_count']} | {r['pattern_unordered_success_count']} | "
            f"{float(r['raw_rounds_fair']):.3f} | {float(r['pattern_unordered_rounds']):.3f} |"
        )
    lines.append("")

    lines.append("## Interpretation")
    lines.append("")
    lines.append(
        "The diagnostic improvement uses a single-solution raw baseline.  The fair "
        "ordered/unordered improvements use exact raw assignment success counts when "
        "enumeration is feasible.  Ordered pattern tuples overcount equivalent pattern "
        "multisets; unordered multiset counts are the fairer pattern basis diagnostic."
    )

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote summary to {out}")


if __name__ == "__main__":
    main()
