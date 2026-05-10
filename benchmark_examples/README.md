# Benchmark Examples

This folder is reserved for public cutting-stock / bin-packing benchmark
instances converted into the paper's tuple format

\[
(C,w,D,\Gamma).
\]

The current draft does not claim a completed OR-Library or BPPLIB
benchmark run.  The benchmark protocol in the paper specifies what must
be reported once those instances are imported:

- classical solution value;
- pricing / pattern generation time;
- number of columns generated;
- feasible and marked pattern-state counts;
- qubit and oracle estimates.

## Minimal Example Format

Use CSV with columns:

```text
name,capacity,lengths,demands,incompat_edges
```

where `lengths` and `demands` are space-separated integer lists and
`incompat_edges` is a semicolon-separated list such as `0-2;1-3`.
