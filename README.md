# Exact Set Cover Benchmark (Python)

[![Competition](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![Rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/57595153/w2-exact-set-cover-clean/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![Reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/57595153/w2-exact-set-cover-clean/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

[make.fun competition](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918) · `owner=57595153` · `repo=w2-exact-set-cover-clean`

## Run

Use Python 3.13 with the standard library. Set `MAKEFUN_INPUT_DIR` and
`MAKEFUN_OUTPUT_DIR` to existing directories (defaults are `/input` and
`/output`). Run `python3 -P -s main.py`. Each `.in` batch produces a matching
`.out` file with one minimum count per instance, or -1 for an uncovered
element. Subsets may overlap.

## Why the search is exact

Each bit represents one element. A unique provider is mandatory. After
selecting mandatory rows, projecting onto the remaining elements can expose
duplicates and subsets of other rows. Replacing any dominated row by its
superset never increases the cost. Repeat until stable, then sum the optima
of independent components.

Within a component, order bits by provider count and neighborhood size.
Every cover must include a provider for the lowest remaining bit. Try all
such choices, starting at the smallest depth allowed by the largest row
sizes. Reject a branch if too many elements remain for its budget or if
a greedy packing finds more pairwise incompatible elements than available
rows. A failed state also fails with any smaller budget. The first feasible
depth is therefore optimal. Worst-case search time and memo storage are
exponential.

Licensed under MIT.
