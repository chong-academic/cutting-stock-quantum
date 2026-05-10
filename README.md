# Pattern-State Quantum Search for Cutting Stock

This repository contains the experiments and reproducibility scripts for the
short paper:

> Pattern-State Quantum Search for Cutting Stock

The paper studies quantum search directly over feasible cutting patterns rather
than raw item-to-bin assignments. Its main technical claim is a nested
feasible-pattern amplification theorem: for a box of size `N`, feasible pattern
set size `f`, and useful marked set size `m`, the oracle cost is
`O(sqrt(N/f) + sqrt(f/m))`, giving a fourth-root profile in the balanced regime
`f ~= sqrt(Nm)`.

## Repository Layout

- `scripts/`: simulation, plotting, benchmark, and circuit-demo scripts.
- `results/`: generated CSV data used by the paper.
- `figures/`, `figures_fair/`, `figures_side/`, `figures_industrial/`, `figures_orlib/`, `figures_toy/`: generated figures.
- `benchmark_examples/`: small public example data and benchmark notes.

## Reproduce Key Outputs

Run commands from this directory in PowerShell.

```powershell
python -m pip install -r requirements.txt
```

```powershell
python .\scripts\simulate_basis.py --output .\results\basis_ratio_grid.csv
python .\scripts\summarize_results.py --input .\results\basis_ratio_grid.csv --output .\results\fair_summary.md
python .\scripts\plot_results.py
```

Side-constrained and industrial-like diagnostics:

```powershell
python .\scripts\simulate_side_constraints.py --output .\results\side_constraints.csv
python .\scripts\plot_side_constraints.py
python .\scripts\simulate_industrial_like.py --output .\results\industrial_like.csv
python .\scripts\plot_industrial_like.py
python .\scripts\estimate_resources.py --output .\results\resource_estimates.csv
```

Toy quantum demos:

```powershell
python .\scripts\toy_amplitude_demo.py
python .\scripts\statevector_oracle_demo.py
python .\scripts\plot_statevector_demo.py
python .\scripts\qiskit_pattern_demo.py
python .\scripts\plot_qiskit_demo.py
python .\scripts\nested_amplification_demo.py
python .\scripts\plot_nested_demo.py
```

OR-Library diagnostics:

```powershell
python .\scripts\orlib_binpack_diagnostics.py
python .\scripts\orlib_greedy_pricing_baseline.py
python .\scripts\orlib_side_constrained_diagnostics.py
python .\scripts\plot_orlib_side_constrained.py
```

