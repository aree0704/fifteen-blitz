# Fifteen Blitz
[![make.fun](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/aree0704/fifteen-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/aree0704/fifteen-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

## Method

The Python entry reads one file of boards. A reverse search done offline counts moves of five named tiles, charging zero for slides of other tiles. Each table keeps the minimum over possible positions of the blank. Four bits per named tile index a dense byte array. Each move toggles just the bits of its moving tile in each ordering. Transposing both positions and home squares gives another reading of the same tables.

Two divisions and their transposes give four bounds. Each entry stores half the excess over Manhattan distance. The search tracks the available excess in the same units. A slide toward home leaves this budget unchanged and a slide away spends one. The depth buckets carry deferred positions to the next round. Each bucket becomes the expansion stack in turn, deepest first. New continuations go on that stack.

Each group name lists five hexadecimal home cells numbered from zero. The two divisions are `01256 37abe 489cd` and `01234 589cd 67abe`. A separate screen of 63,156 divisions on uniform solvable permutations and a comparison of 120 pairs on generated puzzles led to this choice. The generator checks that every excess digit fits in base six. It combines three digits at the same index into one byte, compresses each of the two arrays, and prints each on a single line. Three 256-byte maps extract the digits on demand.

Two integers hold each position. The first is a 60-bit inverse ordering, with one nibble per numbered tile. The second holds the remaining three orderings above a 64-bit board. Two XOR operations update all these fields together. The previous blank cell is kept separately to exclude immediate reversals. The first integer alone identifies the board, since the one cell missing from its numbered tile positions must be the blank.

## Why the answers are optimal

Any real solution is a path in each abstract graph. Its length equals the sum of its charges across a partition. Minimizing each charge independently and minimizing over blank positions can only lower the sum. The maximum across readings remains a lower bound. A zero sum puts every tile home. Every slide changes the checkerboard color of the blank, so a solution has the parity of Manhattan distance. The table sums have this parity too, since each named slide changes that group's Manhattan distance by one.

The search starts at Manhattan distance and adds two after each exhausted round. A position failing any bound waits for the next round. Its budget increases by one unit and all bounds are checked again. This remains valid even if dropping the blank made the heuristic inconsistent.

An expanded board need only be reopened for a strictly shorter prefix. An equal or shorter prefix already generated all useful continuations, including any still waiting. An immediate reversal cancels two slides, so even a continuation excluded because it reverses the earlier arrival could only improve by removing that pair. Thus a shortest path cannot disappear from the search.

Once every bound fits and at most one step remains, Manhattan distance is at most one. Zero means solved. At distance one, fourteen tiles are home. The last tile must be in the goal blank cell, adjacent to the blank at its own home. Sliding that tile finishes the puzzle. Parity and exhaustion of earlier rounds therefore certify the returned length. The process exits immediately only after all solutions have been written and the output file has closed.

The offline two-slide experiment uses the same final test before forming pairs. When at least two moves remain, a solved intermediate position would give a shorter solution in a previously exhausted round. Otherwise the two slides enumerate every continuation except immediate reversals. A failed intermediate bound defers that position intact, and a single slide handles its continuation. An odd length leaves the last forced slide covered by the final test.

## Local measurements

Version 2 uses two 1 MiB arrays and decodes their digits on demand. In 41 paired sweeps with the supplied gVisor driver, all seven public files took **1,124 ms net CPU versus 1,451 ms for commit e2a155b**, a 22.5% reduction. The corresponding nine plain sweeps averaged 753.2 versus 871.3 ms. The machine was shared during these runs. Absolute times varied substantially with load.

An independent timing driver verified the output during every sweep. Its local gVisor measurements below are mean net CPU milliseconds per file with 95% Student intervals. The new reserved cases were generated after freezing the solver.

| Files | Sweeps | Version 2 | Version 1 | Paired saving |
|---|---:|---:|---:|---:|
| 7 public | 61 | 108.34 ± 3.49 | 142.76 ± 4.28 | 34.43 ± 3.10 |
| 30 newly reserved | 11 | 91.21 ± 2.76 | 122.70 ± 4.71 | 31.49 ± 3.15 |
| 30 previously reserved | 11 | 94.36 ± 5.84 | 121.36 ± 3.82 | 27.00 ± 3.51 |
| 250 training | 5 | 120.14 ± 61.21 | 156.68 ± 84.63 | 36.54 ± 24.64 |

The peak wall time in these sandbox sweeps was 0.788 seconds on a training file. The final plain benchmark peaked at 0.436 seconds. The improvement passed the 12% target on local public runs but fell short of halving V1. The contest grader and hidden files were unavailable. The new sample included one transpose of a training board and no direct repeats.

### Historical measurements of version 1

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

Run from this directory with PY pointing to the supplied Python 3.13 executable. C++ is only used for offline experiments and validation. The entry runs main.py and reads patterns.txt beside it. The shipped table has encoded line lengths 284645 and 213737 including LF. The loader reads those exact lengths. When using a different compression library, check the lengths printed by the generator before replacing the shipped file.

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
"$PY" tests/generate.py finalset 8268513 30
"$PY" tests/run_public.py main.py tests/examples .work/train .work/near .work/edges .work/blind .work/finalset
mkdir -p .work/v1
git show e2a155b:main.py > .work/v1/main.py
git show e2a155b:patterns.txt > .work/v1/patterns.txt
"$PY" tests/bench.py .work/v1/main.py main.py 9 train:15
taskset -c 3 "$PY" tests/bench.py .work/v1/main.py main.py 31 practice
taskset -c 3 "$PY" tests/bench.py .work/v1/main.py main.py 11 finalset blind train
"$PY" tests/profile.py main.py 3
"$PY" tests/split.py .work/v1/main.py main.py 9
```

The long benchmarks pin CPU 3. Select an available CPU on a different machine. The short benchmark automatically picks one. The V1 comparison needs the historical commit in the local repository. Run tests from the repository root. The entry passed all 19,338 cases twice with matching bytes, including 15,500 boards within twelve moves, 45 cases with unusual legal layouts and repeats, and both 360-board reserved sets.

For the local sandbox tests set V to the supplied gVisor directory containing runsc, gm.py and null.py.

```sh
"$V/runsc" --rootless --network=none --platform=systrap --ignore-cgroups do "$PY" -P -s "$V/gm.py" 41 "$PWD/tests/examples/input" null="$V/null.py" v1="$PWD/.work/v1/main.py" new="$PWD/main.py"
"$V/runsc" --rootless --network=none --platform=systrap --ignore-cgroups do "$PY" -P -s "$PWD/tests/heat.py" "$V/null.py" "$PWD/.work/v1/main.py" "$PWD/main.py" public=61 finalset=11 blind=11 train=5
```

## Licence

MIT. See LICENSE.
