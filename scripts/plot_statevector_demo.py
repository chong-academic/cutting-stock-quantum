#!/usr/bin/env python3
"""Plot statevector oracle demo output."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="results/statevector_oracle_demo.csv")
    parser.add_argument("--output", default="figures_toy/statevector_oracle_demo.png")
    args = parser.parse_args()

    import matplotlib.pyplot as plt

    rows = list(csv.DictReader(Path(args.input).open("r", encoding="utf-8")))
    xs = [int(r["iteration"]) for r in rows]
    ys = [float(r["success_probability"]) for r in rows]

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(6.0, 3.6))
    plt.plot(xs, ys, marker="o")
    plt.ylim(0, 1.05)
    plt.xlabel("Grover iteration")
    plt.ylabel("marked-pattern probability")
    plt.tight_layout()
    plt.savefig(out, dpi=200)
    plt.close()
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
