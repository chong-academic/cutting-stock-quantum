# Cutting Stock Basis-Ratio Simulation Summary

Input: `.\results\fair_grid.csv`

## Overall

- Total instances: 300
- Exact ordered pattern-tuple counts available with success: 141
- Exact unordered pattern-multiset counts available with success: 232
- Fair rows with raw assignment success counts: 113
- Diagnostic single-solution improvements: 141
- Max diagnostic improvement estimate: 11021.220
- Median diagnostic improvement estimate: 34.627
- Max fair ordered improvement estimate: 4.134
- Median fair ordered improvement estimate: 0.595
- Max fair unordered improvement estimate: 3.043
- Median fair unordered improvement estimate: 0.554

## By Capacity and Type Count

| capacity | types | total | ordered skipped | finite fair unordered | median fair unordered | max fair unordered |
|---:|---:|---:|---:|---:|---:|---:|
| 10 | 3 | 30 | 6 | 26 | 0.597 | 3.043 |
| 10 | 4 | 30 | 21 | 9 | 0.325 | 0.878 |
| 12 | 3 | 30 | 8 | 20 | 0.575 | 1.924 |
| 12 | 4 | 30 | 24 | 8 | 0.501 | 1.282 |
| 14 | 3 | 30 | 4 | 21 | 0.584 | 1.924 |
| 14 | 4 | 30 | 27 | 4 | 0.474 | 0.750 |
| 16 | 3 | 30 | 7 | 22 | 0.659 | 1.924 |
| 16 | 4 | 30 | 24 | 9 | 0.360 | 0.830 |
| 18 | 3 | 30 | 6 | 19 | 0.564 | 1.179 |
| 18 | 4 | 30 | 23 | 8 | 0.336 | 0.969 |

## Top 20 Diagnostic Improvement Instances

| rank | improvement | capacity | types | lengths | demands | total_items | bins | pattern_count | success_count | raw_rounds | pattern_rounds |
|---:|---:|---:|---:|---|---|---:|---:|---:|---:|---:|---:|
| 1 | 11021.220 | 10 | 4 | 5 7 8 9 | 4 2 3 2 | 11 | 9 | 5 | 7560 | 177147.000 | 16.073 |
| 2 | 3521.405 | 14 | 3 | 11 12 13 | 4 4 1 | 9 | 9 | 3 | 630 | 19683.000 | 5.590 |
| 3 | 2580.014 | 12 | 3 | 5 7 8 | 4 4 2 | 10 | 7 | 5 | 1841 | 16807.000 | 6.514 |
| 4 | 2317.312 | 16 | 4 | 7 9 10 15 | 4 1 3 2 | 10 | 8 | 6 | 8400 | 32768.000 | 14.141 |
| 5 | 1856.606 | 18 | 3 | 5 11 17 | 4 4 2 | 10 | 7 | 6 | 3416 | 16807.000 | 9.053 |
| 6 | 1335.906 | 12 | 3 | 5 7 11 | 2 3 4 | 9 | 8 | 5 | 5194 | 11585.238 | 8.672 |
| 7 | 1315.952 | 14 | 4 | 6 10 11 12 | 3 1 2 3 | 9 | 8 | 5 | 5040 | 11585.238 | 8.804 |
| 8 | 1189.485 | 12 | 4 | 4 7 10 11 | 4 2 2 1 | 9 | 7 | 7 | 28875 | 6352.449 | 5.341 |
| 9 | 1036.334 | 14 | 3 | 10 11 13 | 4 2 2 | 8 | 8 | 3 | 420 | 4096.000 | 3.952 |
| 10 | 712.152 | 12 | 3 | 3 4 5 | 3 3 4 | 10 | 5 | 16 | 54456 | 3125.000 | 4.388 |
| 11 | 675.021 | 14 | 3 | 6 12 13 | 4 3 1 | 8 | 7 | 4 | 1295 | 2401.000 | 3.557 |
| 12 | 675.021 | 18 | 3 | 9 15 17 | 4 3 1 | 8 | 7 | 4 | 1295 | 2401.000 | 3.557 |
| 13 | 620.346 | 16 | 4 | 7 10 14 15 | 2 1 3 3 | 9 | 8 | 5 | 1120 | 11585.238 | 18.675 |
| 14 | 537.235 | 10 | 4 | 5 7 8 9 | 2 2 1 4 | 9 | 8 | 5 | 840 | 11585.238 | 21.565 |
| 15 | 465.769 | 16 | 4 | 8 9 10 14 | 4 1 1 3 | 9 | 7 | 5 | 420 | 6352.449 | 13.639 |
| 16 | 456.518 | 14 | 3 | 5 7 8 | 4 1 4 | 9 | 6 | 7 | 2433 | 3174.539 | 6.954 |
| 17 | 405.393 | 18 | 3 | 3 12 14 | 4 2 3 | 9 | 6 | 11 | 28890 | 3174.539 | 7.831 |
| 18 | 405.382 | 18 | 4 | 7 10 15 17 | 3 1 2 2 | 8 | 7 | 6 | 7980 | 2401.000 | 5.923 |
| 19 | 364.357 | 12 | 3 | 2 3 4 | 4 2 4 | 10 | 4 | 33 | 150145 | 1024.000 | 2.810 |
| 20 | 294.446 | 16 | 3 | 3 12 13 | 4 1 4 | 9 | 6 | 9 | 4572 | 3174.539 | 10.781 |

## Top 20 Fair Unordered Improvement Instances

| rank | improvement | capacity | types | lengths | demands | raw success | unordered success | raw rounds | unordered rounds |
|---:|---:|---:|---:|---|---|---:|---:|---:|---:|
| 1 | 3.043 | 10 | 3 | 4 7 9 | 4 2 2 | 2160 | 1 | 27.885 | 9.165 |
| 2 | 1.969 | 10 | 3 | 5 6 8 | 4 2 1 | 360 | 1 | 14.731 | 7.483 |
| 3 | 1.924 | 12 | 3 | 5 7 9 | 3 2 3 | 8640 | 4 | 13.943 | 7.246 |
| 4 | 1.924 | 14 | 3 | 4 12 13 | 2 3 2 | 720 | 2 | 19.718 | 10.247 |
| 5 | 1.924 | 16 | 3 | 5 12 14 | 2 1 4 | 720 | 2 | 19.718 | 10.247 |
| 6 | 1.757 | 16 | 3 | 8 10 12 | 3 2 2 | 2160 | 2 | 11.384 | 6.481 |
| 7 | 1.649 | 16 | 3 | 5 10 15 | 3 2 3 | 9360 | 7 | 13.396 | 8.124 |
| 8 | 1.525 | 16 | 3 | 8 10 13 | 2 3 1 | 120 | 1 | 11.411 | 7.483 |
| 9 | 1.455 | 14 | 3 | 5 8 12 | 2 2 3 | 5040 | 8 | 7.453 | 5.123 |
| 10 | 1.322 | 10 | 3 | 3 4 8 | 3 1 4 | 5040 | 9 | 18.255 | 13.808 |
| 11 | 1.282 | 12 | 4 | 3 8 10 11 | 4 1 1 2 | 17280 | 29 | 9.859 | 7.692 |
| 12 | 1.179 | 18 | 3 | 5 12 16 | 3 2 2 | 1560 | 7 | 7.077 | 6.000 |
| 13 | 1.177 | 14 | 3 | 3 5 12 | 4 3 2 | 26280 | 56 | 8.621 | 7.323 |
| 14 | 1.138 | 16 | 3 | 4 6 15 | 4 1 3 | 25920 | 100 | 8.050 | 7.075 |
| 15 | 1.118 | 10 | 3 | 3 5 8 | 4 3 1 | 16920 | 25 | 4.805 | 4.299 |
| 16 | 1.114 | 12 | 3 | 8 9 10 | 2 1 2 | 120 | 1 | 5.103 | 4.583 |
| 17 | 1.073 | 18 | 3 | 5 8 15 | 2 2 3 | 600 | 7 | 11.411 | 10.637 |
| 18 | 1.052 | 14 | 3 | 5 6 12 | 4 3 1 | 12600 | 9 | 5.568 | 5.292 |
| 19 | 1.039 | 10 | 3 | 4 6 9 | 1 1 4 | 1440 | 7 | 5.692 | 5.477 |
| 20 | 1.017 | 18 | 3 | 5 13 16 | 2 1 3 | 360 | 6 | 6.588 | 6.481 |

## Interpretation

The diagnostic improvement uses a single-solution raw baseline.  The fair ordered/unordered improvements use exact raw assignment success counts when enumeration is feasible.  Ordered pattern tuples overcount equivalent pattern multisets; unordered multiset counts are the fairer pattern basis diagnostic.
