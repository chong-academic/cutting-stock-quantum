#!/usr/bin/env python3
"""Plot Qiskit/Aer demo counts."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="results/qiskit_pattern_demo.csv")
    parser.add_argument("--output", default="figures_toy/qiskit_pattern_demo.png")
    args = parser.parse_args()

    import matplotlib.pyplot as plt

    rows = list(csv.DictReader(Path(args.input).open("r", encoding="utf-8")))
    states = [r["state"] for r in rows]
    probs = [float(r["probability"]) for r in rows]

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(4.8, 3.4))
    plt.bar(states, probs)
    plt.ylim(0, 1.05)
    plt.xlabel("measured pattern state")
    plt.ylabel("probability")
    plt.tight_layout()
    plt.savefig(out, dpi=200)
    plt.close()
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
