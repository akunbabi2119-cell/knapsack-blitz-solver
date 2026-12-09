[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/akunbabi2119-cell/knapsack-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/akunbabi2119-cell/knapsack-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

[0/1 Knapsack Blitz: Fastest Solver Wins — make.fun bounty](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

# 0/1 Knapsack Blitz: Fastest Solver Wins

An exact 0/1 knapsack solver in a single Python 3.13 file (`main.py`,
standard library only) built for speed: it reads a batch of cases and
writes the exact optimal value for each one, picking the fastest exact
method for the shape of every case. No heuristics, no approximations —
every answer is the true optimum.

Entry for the make.fun bounty
"0/1 Knapsack Blitz: Fastest Solver Wins"
(`u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313`).

## I/O

The grader mounts one case at `/input/<id>.in` and reads the answers
from `/output/<id>.out`; `main.py` follows that (with no `/input` it
reads stdin and writes stdout, and with two arguments it reads
`<infile>` and writes `<outfile>`, which is how the checks below run
it locally). Input format: first line `T`, then per case a line `N W`
followed by `N` lines `weight value`. Output: one line per case, the
maximum total value within capacity `W`.

## Algorithm

Per case, useless items are dropped first (heavier than `W`, or worth
0 — they can never help; a weight-0 item of positive value is always
taken). Then the solver picks by the instance's shape, using the
cheapest exact method available — the kit guarantees every case meets
at least one of the four bounds below:

- **Everything fits** — total weight of the usable items is at most
  `W`: the answer is their total value (O(n)).
- **DP over capacities** — `dp[c]` is the best value with weight at
  most `c`. Used when `n × W` is the smaller cost. Small capacities
  use a tight backwards loop; larger ones use one list comprehension
  per item (the shifted value is computed once, via walrus). The
  crossover (W ≈ 400) was measured, not guessed.
- **DP over values** — `dp[v]` is the minimum weight reaching value
  `v`; the answer is the largest `v` with `dp[v] ≤ W`. Used when
  `n × total value` is the smaller cost, with the same
  loop/comprehension split.
- **Meet-in-the-middle** — for `n ≤ 30` when both DPs would cost
  more: all subsets of each half that fit, the right half sorted and
  pruned to its Pareto frontier, the left half binary-searched
  against it.

One exact pruning runs before the DP choice: when there are far more
items than capacity slots (`n > 2W`), only the top `W // w` items by
value are kept for each weight `w` — a feasible solution holds at most
`W // w` items of weight `w`, and swapping a taken item for an
untaken higher-valued item of the same weight never hurts, so some
optimum survives the cut. On a 20,000-item, `W = 60` case this drops
the solver from ~62 ms to ~15 ms.

Parsing is one `map(int, data.split())` over the whole file, and the
program is deterministic: no clock, no randomness, no network.

## Verification

- All 4 public examples (`ex1-brief`, `ex2-brief`, `ex3-edges`,
  `p1-practice`) match their reference outputs byte for byte.
- 300 random small cases (N ≤ 18, including weights/values 0 and up
  to 10^18) match brute-force enumeration exactly; 500 more
  random repeated-weight cases verify the weight-group pruning
  against brute force.
- Synthetic hidden-style batches all match independent references
  (plain-loop DP, Pareto-frontier DP, or closed form): 1,500 small
  random cases; 3 × 15,000 all-fit items; N = 20,000, W = 4,000 with
  only 250 usable items; 40 mixed cases; N = 26/28/30
  meet-in-the-middle with weights up to 10^12; N = 150, W = 8,000;
  N = 20,000, W = 60; 2 × N = 500 with values 1–4.
- `node <kit>/cli/makefun.mjs check --kit <kit> --repo <entry>
  --worktree`: all applicable gates pass (the transcript gate is
  handled by the parent agent at bundle/submit time).

## Benchmark

Solver-only CPU time, best of 5 runs, local Python 3.12 (the grader
runs Python 3.13, about 4–5× slower, and counts interpreter start-up
separately via the null-entry control, so these are the times to
compare against the caps):

| test | time | cap |
| --- | --- | --- |
| ex1-brief | 0.01 ms | 1000 ms |
| ex2-brief | 0.00 ms | 1000 ms |
| ex3-edges | 0.03 ms | 1000 ms |
| p1-practice (20 cases, N 80–120, W 500–800) | 69.9 ms | 1600 ms |
| 1,500 small random cases | 11.5 ms | 1500 ms |
| 3 × 15,000 all-fit items | 25.5 ms | 1500 ms |
| N = 20,000, W = 4,000 (250 usable) | 45.7 ms | 1500 ms |
| N = 26/28/30 meet-in-the-middle | 73.6 ms | 1600 ms |
| N = 150, W = 8,000 | 57.8 ms | 1600 ms |
| N = 20,000, W = 60 | 15.3 ms | 1600 ms |
| 2 × N = 500, values 1–4 | 120.8 ms | 1600 ms |

## Run it

```sh
python3 main.py <input-file> <output-file>
```

No arguments reads `/input/<id>.in` and writes `/output/<id>.out`
when that mount exists, otherwise stdin/stdout.
