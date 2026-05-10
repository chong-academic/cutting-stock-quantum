#!/usr/bin/env python3
"""Qiskit/Aer demo for a tiny pattern-state Grover call.

The demo uses two qubits to encode four feasible cutting patterns.  The
marked pattern is represented by |11>.  One Grover iterate raises the
marked probability from 1/4 to 1 in the noiseless simulator.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path


def build_circuit():
    from qiskit import QuantumCircuit

    qc = QuantumCircuit(2, 2)
    # Uniform pattern-state superposition over four feasible patterns.
    qc.h([0, 1])
    qc.barrier()

    # Oracle: mark |11> by a controlled-Z.
    qc.cz(0, 1)
    qc.barrier()

    # Diffusion about the uniform state.
    qc.h([0, 1])
    qc.x([0, 1])
    qc.cz(0, 1)
    qc.x([0, 1])
    qc.h([0, 1])
    qc.barrier()

    qc.measure([0, 1], [0, 1])
    return qc


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--shots", type=int, default=4096)
    parser.add_argument("--output", default="results/qiskit_pattern_demo.csv")
    parser.add_argument("--circuit-output", default="results/qiskit_pattern_demo_circuit.txt")
    args = parser.parse_args()

    from qiskit import transpile
    from qiskit_aer import AerSimulator

    qc = build_circuit()
    sim = AerSimulator()
    tqc = transpile(qc, sim)
    result = sim.run(tqc, shots=args.shots).result()
    counts = result.get_counts()

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["state", "count", "probability"])
        writer.writeheader()
        for state in sorted(counts):
            writer.writerow(
                {
                    "state": state,
                    "count": counts[state],
                    "probability": counts[state] / args.shots,
                }
            )

    circuit_out = Path(args.circuit_output)
    circuit_out.parent.mkdir(parents=True, exist_ok=True)
    circuit_out.write_text(
        "\n".join(
            [
                str(qc.draw(output="text")),
                "",
                f"depth={tqc.depth()}",
                f"ops={dict(tqc.count_ops())}",
                f"counts={counts}",
            ]
        ),
        encoding="utf-8",
    )
    print(f"depth={tqc.depth()}, ops={dict(tqc.count_ops())}, counts={counts}")


if __name__ == "__main__":
    main()
