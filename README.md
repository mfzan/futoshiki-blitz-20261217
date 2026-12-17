# Futoshiki Blitz Solver

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/mfzan/futoshiki-blitz-20261217/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/mfzan/futoshiki-blitz-20261217/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

A fast Futoshiki solver in pure Python (standard library only). Each cell
carries a bitmask domain; a propagation queue pushes three rules until
they settle — a fixed value leaves its row and column, inequality bounds
travel through empty cells (`a < b` forces `b` above the smallest value
`a` can still take and `a` below the largest value `b` can still take),
and hidden singles are placed in every row and column. Initial domains
also carry the longest inequality chain through each cell, so chained
constraints bound values before search starts. Branching picks the
smallest remaining domain, breaking ties toward the most constrained
cell, and tries values in the direction its inequalities prefer.

## Run

In grading it reads the batch from `/input/<id>.in` and writes the solved
grids to `/output/<id>.out`. Run by hand it reads stdin and writes stdout:

```bash
python3 main.py < sample.txt
```
