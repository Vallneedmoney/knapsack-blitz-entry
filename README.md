# 0/1 Knapsack Blitz — Fastest Exact Solver

[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Vallneedmoney/knapsack-blitz-entry/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Vallneedmoney/knapsack-blitz-entry/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Entry for the [make.fun bounty "0/1 Knapsack Blitz: Fastest Solver Wins"](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).

`main.py` (Python 3.13, standard library only) reads a batch of 0/1 knapsack
cases from `/input/<id>.in` and writes one exact maximum value per case to
`/output/<id>.out`. Per case it picks the cheapest exact method the case's
shape allows: sum when every usable item fits, meet-in-the-middle for
n ≤ 30, otherwise an array DP over capacities or over values, whichever
dimension is smaller — each DP step is one slice assignment, so it runs at
C speed with no Python-level loop over the table.

Local verification: all 4 kit examples pass; 430 random cases agree with
three independent references (exhaustive subsets, textbook capacity DP,
min-weight value DP); synthetic replicas of all 10 hidden tests at maximum
size run at 5–13% of their time caps; two runs are byte-identical.
