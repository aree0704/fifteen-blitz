# Fifteen Blitz
[![make.fun](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/aree0704/fifteen-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/aree0704/fifteen-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

## Method

The Python entry reads one file of boards. A reverse search done offline counts moves of five named tiles, charging zero for slides of other tiles. Each table keeps the minimum over possible positions of the blank. Four bits per named tile index a dense byte array. Each move toggles just the bits of its moving tile in each ordering. Transposing both positions and home squares gives another reading of the same tables.

Two divisions and their transposes give four bounds. Each entry stores half the excess over Manhattan distance. The search tracks the available excess in the same units. A slide toward home leaves this budget unchanged and a slide away spends one. The depth buckets carry deferred positions to the next round. The deepest waiting positions run first, and new continuations go on the same stack.

Each group name lists five hexadecimal home cells numbered from zero. The two divisions are `01256 37abe 489cd` and `01234 589cd 67abe`. A separate screen of 63,156 divisions on uniform solvable permutations and a comparison of 120 pairs on generated puzzles led to this choice. The generator checks that every excess digit fits in base six. It combines three digits at the same index into one byte, compresses each of the two arrays, and prints each on a single line. Six byte translations recover the exact costs in excess units.

## Why the answers are optimal

Any real solution is a path in each abstract graph. Its length equals the sum of its charges across a partition. Minimizing each charge independently and minimizing over blank positions can only lower the sum. The maximum across readings remains a lower bound. A zero sum puts every tile home. Every slide changes the checkerboard color of the blank, so a solution has the parity of Manhattan distance. The table sums have this parity too, since each named slide changes that group's Manhattan distance by one.

The search starts at that lower bound and adds two after each exhausted round. A position failing any bound waits for the next round. Its budget increases by one unit and all bounds are checked again. This remains valid even if dropping the blank made the heuristic inconsistent.

The first packed ordering identifies the entire board because the only unused cell is the blank. An expanded board need only be reopened for a strictly shorter prefix. An equal or shorter prefix already generated all useful continuations, including any still waiting. An immediate reversal cancels two slides, so even a continuation excluded because it reverses the earlier arrival could only improve by removing that pair. Thus a shortest path cannot disappear from the search. Zero remaining moves with all bounds satisfied implies a solved board, and the first such round proves the minimum.

## Local measurements

The comparison program in lab/yard.py uses bucketed A* with a single division and its transpose. It reopens a position after an improved path and propagates the maximum path bound, so an inconsistent estimate cannot strand a node in a past bucket. It was built locally from the published description. The official reference and hidden cases were unavailable.

Mean net CPU in milliseconds per file, with 95% intervals across paired sweeps on one CPU using the supplied Python 3.13.18.

| Files | Sweeps | Entry | Comparison | Paired saving |
|---|---:|---:|---:|---:|
| All 7 public | 31 | 70.52 ± 0.88 | 88.08 ± 1.46 | 17.56 ± 1.30 |
| 5 practice only | 31 | 92.38 ± 1.08 | 116.89 ± 1.57 | 24.51 ± 1.12 |
| 30 reserved | 31 | 64.64 ± 0.37 | 83.33 ± 0.73 | 18.69 ± 0.52 |
| 250 training | 11 | 65.44 ± 1.34 | 90.21 ± 1.73 | 24.77 ± 0.47 |

The largest wall time for the entry in those sweeps was 0.198 seconds. The local speedup fell short of halving CPU. See NOTES.md for the search and setup costs.

## Rebuilding

Run from this directory with PY pointing to the Python 3.13 executable. C++ is only used for offline experiments and validation. The entry runs main.py and reads patterns.txt beside it.

```sh
mkdir -p .work
export TMPDIR="$PWD/.work"
g++ -O3 -std=c++17 lab/build.cpp -o .work/build
.work/build 01235 489cd 67abe 01256 37abe 01234 589cd
"$PY" lab/pack.py .work/yard.txt 01235 489cd 67abe
"$PY" lab/pack.py patterns.txt triples 01256.delta 37abe.delta 67abe.delta 489cd.delta 01234.delta 589cd.delta
```

## Tests

Set KIT to the official kit directory. Copy only the examples, once. The public runner uses fresh inputs and writes to out/ unless MAKEFUN_OUTPUT_DIR is set.

```sh
cp -r "$KIT/examples" tests/
"$PY" tests/run_public.py
g++ -O3 -std=c++17 tests/oracle.cpp -o .work/oracle
g++ -O3 -std=c++17 tests/filter.cpp -o .work/filter
"$PY" tests/generate.py near
"$PY" tests/generate.py edges
"$PY" tests/generate.py train 6721 250
"$PY" tests/generate.py blind 63852 30
"$PY" tests/run_public.py main.py tests/examples .work/train .work/near .work/edges .work/blind
"$PY" tests/run_public.py lab/yard.py tests/examples .work/train .work/near .work/edges .work/blind
"$PY" tests/bench.py lab/yard.py main.py 9 train:15
taskset -c 3 "$PY" tests/bench.py lab/yard.py main.py 31 practice blind
taskset -c 3 "$PY" tests/bench.py lab/yard.py main.py 11 train
"$PY" tests/profile.py main.py 3
"$PY" tests/split.py lab/yard.py main.py 9
```

The last two benchmarks use the CPU number used for the measurements. Select an available CPU on a different machine. The short benchmark automatically picks one. All tests run from the repository root. Both retained solvers passed all 18,978 cases twice with matching bytes, including 15,500 boards within twelve moves, 45 cases with unusual legal layouts and repeats, and all 360 reserved boards.

## Licence

MIT. See LICENSE.
