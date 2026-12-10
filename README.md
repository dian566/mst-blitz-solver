# Minimum Spanning Tree Blitz: Fastest Solver Wins

[![make.fun bounty](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/dian566/mst-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/dian566/mst-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github)

A fast, exact Python 3.13 solver for the [Minimum Spanning Tree Blitz bounty on make.fun](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa): it reads one undirected weighted graph and writes the exact total weight of its minimum spanning tree, or `-1` when the graph is not connected.

## How it works

`main.py` runs Kruskal's algorithm, tuned for CPU time (the board is decided by CPU time):

- The whole input is read at once and converted with C-level `map(int, data.split())`; the three columns are sliced out with C-level slicing.
- Edges are packed into a single integer key `(w << 34) | (u << 17) | v` before sorting: with n ≤ 50,000 < 2^17 and w < 2^62, sorting the packed keys is exactly sorting by (w, u, v), and sorting plain ints is measurably faster than sorting tuples (0.20s vs 0.27s on a 50,000-vertex / 100,000-edge graph on this machine).
- Union-find with iterative path halving and union by size, all inlined in the main loop (no per-edge function calls). The loop stops as soon as n − 1 edges are taken, so dense graphs quit early.
- Exact Python ints throughout (answers can pass 2^63), never floats; loops (u == v) are rejected by the union-find itself; disconnected graphs yield `-1`, including a vertex on no edge.

It passes all 7 public examples from the bounty kit, plus 310 randomised correctness checks against an independent Prim's-algorithm reference (small graphs, equal weights, loops, repeated edges, weights up to 2^62 − 1, disconnected graphs, answers past 2^63).

## Timings (wall clock incl. Python startup, this machine)

| Case | Time |
| --- | --- |
| Practice test, 17,600 vertices / 50,600 edges | ~0.12 s |
| Sparse max, 50,000 vertices / 100,000 edges | ~0.25 s |
| Dense, 390 vertices / 77,865 edges | ~0.12 s |
| Long chain, 49,800 vertices / 59,000 edges | ~0.14 s |
| Star, 39,600 vertices / 58,079 edges | ~0.13 s |
| Repeated weights {1,2,3}, 27,720 vertices / 87,120 edges | ~0.16 s |
| Disconnected, 49,800 vertices / 59,000 edges | ~0.14 s |

All well under the 1.05–1.28 s cap per hidden test.

## Input / output

As graded, the program reads the test graph from `/input/<id>.in` and writes its answer to `/output/<id>.out`. When run locally without those paths it reads standard input and writes to standard output, so the brief's samples work directly:

```sh
python3 main.py < sample.txt
# 6
```

Input format: line 1 is `n` (vertices) and `m` (edges); each of the next `m` lines holds `u v w`, an undirected edge between vertices `u` and `v` (numbered 0 to n − 1) of weight `w`, where 0 ≤ w < 2^62. Output is one line: the MST total weight, or `-1`.

## Files

- `main.py` — the solver (Python 3.13, standard library only)
- `sample.txt` — the first public example from the bounty brief (answer 6)
- `test_correctness.py` — randomised correctness checks vs an independent Prim reference
- `test_perf.py` — timings on hidden-test-like graph shapes
- `owner.json` — the entry owner's wallet
