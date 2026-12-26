# Experiment log

All times here are local. A file includes interpreter launch and shutdown. The official code and hidden files are unavailable. The local A* yardstick implements the published tie preference of depths through six followed by greatest depth. Only the rough work filter in tests/filter.cpp stops at a node cap. It rejects candidates, never producing contest answers. Every retained test distance comes from a separate 6-6-3 search with full blank information and solution replay. A plain breadth-first search also labels the entire radius-12 ball.

## Sampling

The training seed 6721 produced 3,000 boards in 250 files. Of these, 1,450 are ordinary natural draws and 250 are extra long natural draws biased to high Manhattan and table bounds. The rest are 650 walks, 350 Manhattan traps and 300 table traps. A trap has an initial exact prefix certified by the increasing bound, then a strictly decreasing bound along a path still proven optimal. The counts at distances 55 through 60 are 71, 119, 48, 33, 8 and 4. The proxy uses groups 01245,367ab,89cde in hexadecimal zero-based home squares. Its 60–16,000 expansion window omitted ten public boards, so the proxy is approximate. The reserved seed 63852 has 360 boards in 30 files.

## Early experiments

The first 25 training files contain 300 boards. lab/shapes.py enumerates connected divisions. lab/trials.cpp compares their expansion counts. Censored screening used 80,000 per board for 27 single divisions and 50,000 for 84 pairs. Finalists were counted again to completion. These counts include every failed depth iteration. The benchmark solver has no cutoff.

| Readings | Selected divisions | IDA* expansions | Failed iterations |
|---|---|---:|---:|
| 2 | 01245,367ab,89cde | 6,047,304 | 1,976,924 |
| 2 | 01235,489cd,67abe | 3,775,153 | 1,324,384 |
| 4 | 01256,37abe,489cd and 01234,589cd,67abe | 1,960,433 | 669,997 |
| 2 with blank | selected single | 2,491,836 | 879,219 |
| 4 with blank | selected pair | 1,276,058 | 435,594 |

Encoding trial on the original groups, using level 5 DEFLATE and printable text. Median decode CPU across 17 repetitions excludes reading and imports.

| Storage | Text bytes | Decode ms |
|---|---:|---:|
| Dense absolute | 790329 | 11.89 |
| Dense with filled holes | 746789 | 9.14 |
| Compact absolute | 557417 | 7.10 |
| Dense Manhattan excess | 389225 | 7.85 |
| Compact excess | 205753 | 3.71 |
| Two excess values per printable byte | 786240 | 0.73 |

The two-value encoding needs compact permutation ranks and incremental Manhattan. Three base-five digits need 125 symbols, beyond printable ASCII. The selected single division even contains eight excesses of five in one group.

## First paired measurements

Times use the supplied Python 3.13.18 with -P -s on CPU 3. Initial load averages ranged from 4.6 to 8.0 on six processors. Each benchmark alternated A/null/B and B/null/A. CPU is user plus system by wait4. Intervals are two-sided 95% Student intervals on paired whole sweeps of the same files. They describe run noise on this host. They do not estimate generalization to hidden boards.

| Method | Public net ms | Expanded per file | ns per expansion | Setup ms | Decision |
|---|---:|---:|---:|---:|---|
| Initial division A* | search 333.8 | 94572 | 3530 | 14.69 | Weak partition |
| Initial division DFS | search 506.8 | 440701 | 1150 | similar | Too many revisits |
| Selected A* | 142.83 | 39755 | 3330 | 13.36 | Yardstick |
| Selected IDA* with duplicates suppressed | 165.87 | 89180 | 1517 | 14.37 | More work |
| Four reads, IDA* | 136.44 | 44765 | 2462 | 22.64 | Slower on training |
| Deferred, sorted by depth | 132.80 | 25145 | 4152 | extra imports | Sorting overhead |
| Deferred, FIFO | search 148.83 | 40259 | 3697 | same | Too many expansions |
| Deferred, layers of increasing depth at round start | search 234.67 | 54241 | 4326 | same | Too many expansions |
| Deferred, stack | search 162.19 | 41522 | 3906 | same | Too many expansions |
| Deferred, depth buckets | 127.80 | 25109 | 3858 | 18.76 | First improvement |

The bucket version won 15.03 ± 4.37 ms per public file and 17.13 ± 6.05 on the first 15 training files in seven paired sweeps. The latter averaged 145.43 versus 162.56 ms. Setup includes all six tables, imports and move metadata. Compile was 1.38 ms, and search 96.87 ms in a separate three-repeat median profile. The other rows use separate runs. Per-board measurements are reproducible with tests/profile.py.

Full unprojected 6-6-3 with groups 012456,89acde,37b took 3,433,450 expansions over the same 300 boards. The alternative 012345,6789ab,cde took 4,851,973. Coarsening by taking minima cannot reduce the set below the solution threshold on any given path. The full tables already lost in failed iterations to the four 5-tile readings (1,135,502 and 1,633,684 against 669,997). Keeping blank information directly would require 96 MiB of inflated arrays for six 5-tile groups.

## Partition search

lab/universe.cpp contracts each connected component of zero-charge blank slides. The graph has 874,080 vertices and 5,765,760 directed edges. BFS from each goal up to diagonal symmetry scores all 3,003 five-square sets. The 4,096 fresh permutations use a fixed parity correction on two numbered tiles. Each solvable permutation has exactly two preimages. Of 63,156 partitions up to transpose, the two used in the entry placed first and fourth on mean lower bound, 172,725/4,096 and 172,425/4,096. Their selection did not use the public files.

lab/order.cpp then measured search with reopening on generated boards. It computes all estimates when generating, so it need not retry a deferred board until its actual threshold. The Python entry can defer after just one failed reading. Rare jumps across two thresholds can change the order in a bucket. The counts are for comparing designs.

| Screening experiment | Boards per setting | Settings | Best expansions |
|---|---:|---:|---:|
| Pairs from top 16, shallow preference through depth 6 | 600 | 120 | 1,347,488 |
| Triples from top 16, same order | 600 | 560 | 1,159,525 |
| Depth cutoff and secondary score on first pair | 3000 | 45 | 5,742,407 |
| Pairs, deepest first | 3000 | 120 | 5,781,996 |

The next pair in the full comparison took 5,860,644 expansions. With the chosen pair, the initial shallow preference took 6,596,152. Secondary ordering by the sum of heuristic gaps saved under 0.7% over pure depth. Computing all four estimates and sorting for that saving looked unattractive.

To reproduce the two principal screens after generating the training set, use the commands below. Group order within a division has no effect on its sum.

```sh
g++ -O3 -std=c++17 lab/universe.cpp -o .work/universe
g++ -O3 -std=c++17 lab/order.cpp -o .work/order
.work/universe > .work/uniform
sort -nr .work/uniform > .work/ranked
awk 'NR<=16{for(i=1;i<NR;i++) print 0,0,a[i],$2; a[NR]=$2}' .work/ranked > .work/pairs
"$PY" tests/corpus.py train > .work/training
.work/order .work/pairs < .work/training > .work/scores
sort -n .work/scores | head
```

## Implementation experiments

The one-minute load average fell from about 7 to below 1 during this phase. Compare differences within pairs. The following net CPU readings are per public file. Search nanoseconds and setup come from separate profiles. A dash indicates that the measurement was not isolated. The main program has no experiment switches.

| Idea | CPU ms | Expansions/file | ns/expansion | Setup ms | Decision |
|---|---:|---:|---:|---:|---|
| Eager estimates, six shallow plies | 89.26 | 25097 | 2754 | — | Lost 12.25 ± 0.86 ms |
| Pure depth, cyclic collection off | 81.79 | 25309 | 2377 | — | Similar public CPU, won 9.68 ± 1.10 on training sample |
| Check duplicates after estimates | 77.05 | 25309 | 2543 | — | Won 2.20 ± 1.09 public and 10.13 ± 0.76 training with depth order |
| Meet radius 10 | 84.61 | 25184 | 2423 | — | Saved only 125 nodes at 78,478 text bytes |
| Breadth by dictionary comprehension | 215.61 | 96425 | 2066 | — | Faster expansions, excessive width |
| Two-bit clamped excess, four readings | 74.23 | 25490 | 2398 | 14.54 | Paired advantage 0.73 ± 1.03, inconclusive |
| Two-bit clamped excess, six readings | 90.33 | 23021 | 2847 | 19.30 | Lost 14.50 ± 1.13 |
| Three exact base-six digits per byte | 73.16 | 25309 | 2157 | 10.72 | Retained, saves decode time and space |
| Test children before pushing | 79.75 | — | — | — | Lost 9.39 ± 1.13 |
| Resume from first failed reading | 75.23 | — | — | — | Lost 4.73 ± 1.71 |

The radius-10 experiment uses an exact BFS set of 3,754 states. With ten moves left a hit proves a solution in the round and a miss defers the position. Earlier completed rounds rule out a shorter hit. Even a single-bit improvement for each blank position, expressed as a 16-bit mask per pattern index, took 864,988 compressed bytes before text encoding or base costs.

Capping the excess at three preserves admissibility but weakens the bound. The four-reading version occupied 423,110 bytes. The six-reading version with extra division 02367,1458c,9abde occupied 635,821 bytes. The final lossless format instead pairs equal indices across related tables. Testing all ten ways to split six arrays into triples selected A/B/F and C/D/E. Over 101 alternating reads, median CPU fell from 12.58 to 9.99 ms. The two-line text occupies 498,382 bytes. A further palette experiment found 1,073 distinct six-value tuples. Lossless 2,048-entry block palettes were slower than the two triples (9.58 vs 7.76 ms on a later run). A single 256-entry palette would lose 20,914 units of excess summed over the six arrays.

No code in the solver depends on the example names, solutions, timing, or node counts. Experimental C++ files and Python scripts in lab and tests are offline tools only.

## Frozen run

The final selection preceded all solver runs on seed 63852. Both programs returned the oracle distances and identical bytes twice on the 73 public, 3,000 training, 360 reserved, 15,500 near-goal and 45 layout cases. Layout tests include paths to each of the 16 blank positions, a perimeter walk, repeated solved boards and 1, 2 and 14 boards per file. Both text table files rebuilt identically. For each of the seven distinct groups the builder checked all 524,160 valid placements against all possible blank locations, the goal, parity and Bellman inequalities on the original graph. These inequalities telescope along any path to the goal. It separately checked eight placements per group with a forward Dijkstra search.

The 31-sweep public comparison was 70.524 ± 0.878 versus 88.080 ± 1.460 ms/file. On the five practice files only it was 92.376 ± 1.081 versus 116.888 ± 1.570. On all 30 reserved files it was 64.639 ± 0.373 versus 83.331 ± 0.728. The 11-sweep run over all 250 training files gave 65.444 ± 1.335 versus 90.213 ± 1.727. Paired savings were respectively 17.556 ± 1.298, 24.512 ± 1.122, 18.692 ± 0.522 and 24.769 ± 0.465. Across those final benchmarks the entry's worst wall time was 197.76 ms in b0008. Earlier trials under contention and slower prototypes did exceed 500 ms. There is no wall-time guarantee for every possible solvable puzzle or every grader.

### CPU attribution

tests/split.py used 31 sweeps of seven public files on CPU 3. The probe measures the child process clock across phases and obtains total CPU from wait4. Exit includes the small final report, teardown and accounting residual. Startup includes the probe itself, and its null uses the same wrapper. These gross phase measurements in milliseconds are separate from the uninstrumented net timings above.

| Program | Start | Compile and imports | Tables and setup | Search | I/O | Exit | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| Entry | 9.114 | 2.295 | 12.711 | 57.569 | 0.231 | 3.003 | 84.923 |
| Yardstick | 9.166 | 2.136 | 12.566 | 76.280 | 0.250 | 3.180 | 103.578 |
| Null probe | 9.137 | 0 | 0 | 0 | 0.002 | 1.855 | 10.994 |

### Board-level profile

Each cell gives expansions / median CPU nanoseconds per expansion for the entry. Rows follow input order starting at one. The solved board has no expansions. A profile uses repeated in-process solves without instrumentation, then a separate solve counts every neighbor-list access. The public figures are medians of 21 solves per board. Total per-board CPU includes the root and cleanup. To reproduce the full listing including microseconds, run `"$PY" tests/profile.py main.py 21`. Append `blind 30` or `train 250` for the generated sets.

| Board | ex1 | ex2 | p1 | p2 | p3 | p4 | p5 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 9/2833 | 0/— | 3122/2211 | 46/1765 | 774/2118 | 867/2066 | 401/2264 |
| 2 | | 1/11900 | 3539/2101 | 3137/2837 | 208/1937 | 360/2163 | 3073/2189 |
| 3 | | 3/4967 | 506/1944 | 1552/2480 | 556/2153 | 1273/2143 | 210/2133 |
| 4 | | 6/3067 | 6072/2046 | 10933/2191 | 156/2047 | 5148/2107 | 1088/2306 |
| 5 | | 8/3212 | 5345/2095 | 1321/2205 | 8181/2041 | 3542/2127 | 2333/2532 |
| 6 | | 13/2362 | 475/1933 | 2794/2029 | 1124/2143 | 441/2212 | 859/2399 |
| 7 | | 13/2923 | 6850/2207 | 745/2131 | 4544/2179 | 2176/1989 | 2486/1954 |
| 8 | | 51/2267 | 1799/2178 | 812/2141 | 1190/2126 | 759/1947 | 631/2008 |
| 9 | | 18/2422 | 1196/1992 | 1330/2169 | 3343/2304 | 2924/2066 | 78/1821 |
| 10 | | 21/1900 | 2077/2033 | 5581/2180 | 1271/2166 | 9759/2114 | 6054/1940 |
| 11 | | 42/2214 | | 265/1892 | 1572/2152 | 1067/2255 | 6649/2236 |
| 12 | | 72/2031 | | 7510/2092 | 3667/2031 | 2746/2482 | 22312/2261 |
| 13 | | | | 385/2089 | | | 5694/2738 |

| Profile | Solves per board | Entry expansions/file | Entry ns/node | Yardstick expansions/file | Yardstick ns/node |
|---|---:|---:|---:|---:|---:|
| Public | 21 | 25309 | 2185 | 39755 | 1916 |
| Reserved | 11 | 23073 | 2182 | 37647 | 1870 |
| Training | 9 | 23134 | 2193 | 40877 | 1843 |

The reserved set contained zero duplicates or transposes of any training or public board. The faster solver spends more CPU per node but expands substantially fewer. The time goal of half the yardstick remains open. The experiments compared full six-tile tables before projection, without optimizing any projected partition. They also did not test every possible blank-aware representation or a longer move-history automaton. The three most recent alternatives, block palettes, immediate testing at generation and resumption from the previous failed bound, did not produce a reliable overall improvement.

## Further work

1. Try different tile permutations inside each packed column to align common residuals. Measure total decode CPU and search locality.
2. Evaluate a compact blank correction only for columns in which the blank is trapped most often, with each correction proved by the full graph.
3. Construct a finite-state filter for equal-length routes around a square. Keep a canonical shortest label for each local permutation and verify that replacing rejected labels always shortens the path or decreases its lexicographic rank.

# Revision 2

The reference for this section is the entered V1 at e2a155b, including its own copy of patterns.txt. Earlier sections compare V1 against the original local yardstick. The same 498,382-byte text file was rebuilt and compared byte for byte. Exhaustive slide checks established the following maxima for the six patterns, in A through F order.

| Quantity | A | B | C | D | E | F |
|---|---:|---:|---:|---:|---:|---:|
| Increase in projected pattern cost | 7 | 7 | 5 | 5 | 5 | 7 |
| Increase in stored excess | 3 | 3 | 3 | 3 | 3 | 3 |
| Loss of budget including one move | 4 | 4 | 3 | 3 | 3 | 4 |

The check moves each tile of each valid pattern into every adjacent free cell. Leaving out the blank can produce large jumps. A carried upper estimate plus three can discharge an excess test, but cannot reject a state. Cost updates and the skip test were both slower. The original order of the four tests took 7,325,990 readings on 600 training boards, the minimum over all 24 orders. In isolation the four bounds rejected 814903, 802560, 810430 and 791932 positions, with overlap.

## Paired experiments

All CPU columns below give milliseconds summed over the seven public files after subtracting the null process. Each row is a separate pairing. Plain CPU used wait4 pinned to CPU 3. Sandbox CPU used the supplied gm.py with runsc systrap and no network. Both alternate order. The machine was shared and the one-minute load average varied from below 2 to over 11 on six CPUs. Compare across columns within each row. Faults are gross plain minor faults on ex1 and p5. Short screens were used to decide what to test longer.

| Experiment | Plain V1 / test | Sandbox V1 / test | Sandbox sweeps | Faults ex1 / p5 | Result |
|---|---:|---:|---:|---:|---|
| Immediate exit | 912 / 862 | 1569 / 1422 | 9 | 3613 / 5835 | Keep after closing file |
| Inflate into 1 MiB plus one | 787 / 765 | 1656 / 1588 | 9 | 3650 / 5789 | Excess capacity costs pages |
| Two packed arrays, plus one | 816 / 811 | 1758 / 1613 | 9 | 2368 / 4508 | Prefer exact size |
| Two packed arrays, exact size | 691 / 662 | 1633 / 1587 | 9 | 1898 / 4551 | Keep packed with smaller nodes |
| One 256-code palette | 719 / 686 | 1713 / 1650 | 9 | 1664 / 4127 | Lost 20,914 excess units |
| Pair, no intermediate check | 712 / 776 | 1924 / 2276 | 5 | 3735 / 6544 | Too many grandchildren |
| Pair, one check | 764 / 796 | 1538 / 1758 | 5 | 3733 / 5977 | Still expensive |
| Pair, two checks | 820 / 814 | 1962 / 1914 | 5 | 3733 / 5743 | Small uncertain difference |
| Pair, four checks | 768 / 760 | 1800 / 1956 | 5 | 3733 / 5509 | Extra work |
| Batch 8 | 755 / 782 | 2195 / 2050 | 4 | 3430 / 5788 | Mixed results |
| Batch 16 | 830 / 863 | 1925 / 2093 | 4 | 3430 / 5803 | Drop |
| Batch 32 | 862 / 900 | 1943 / 2150 | 4 | 3430 / 5816 | Drop |
| Batch 64 | 909 / 980 | 1733 / 2005 | 4 | 3430 / 5816 | Drop |
| Batch 128 | 867 / 1048 | 1750 / 2388 | 4 | 3430 / 5817 | Drop |
| Batch 256 | 847 / 1235 | 1698 / 2217 | 4 | 3430 / 5818 | Drop |
| Correct four carried sums | 916 / 1298 | 1170 / 1588 | 5 | 4772 / 7309 | Larger nodes and move metadata |
| Skip using safe upper bound | 623 / 783 | 1642 / 2126 | 5 | 4773 / 7309 | Few skips, also paid metadata setup in this screen |
| Single 304-bit word, expanded digits | 989 / 848 | 2105 / 2001 | 11 | 3283 / 5159 | Smaller queue |
| Single word with packed digits | 945 / 822 | 2010 / 1622 | 13 | 1740 / 3770 | First candidate, only 8.5% gain in quieter repeat |
| Expand only first three digits | 850 / 767 | 1281 / 1198 | 17 | 2555 / 4654 | Drop |
| Split 120 and 184 bits | 802 / 717 | 1839 / 1544 | 21 | 1786 / 3967 | Subsequent 41 sweeps measured 12.25% |
| Read known byte counts | 904 / 814 | 1798 / 1467 | 13 | 1716 / 3761 | Keep |
| Reuse buckets as stacks | 871 / 780 | 1923 / 1540 | 31 | 1727 / 3776 | Keep |
| Split 60 and 244 bits | 531 / 490 | 645 / 540 | 31 | 1726 / 3680 | Keep |

A three-word layout lost 588 to 579 ms in the direct sandbox comparison. Moving the five byte arrays into local arguments saved a further 2.89 ± 1.52 ms per file over 41 sandbox sweeps. The last four screens gave no reliable improvement. Binding the dictionary lookup early cost 518 versus 515 ms. Traversing buckets with reversed took 517 versus 517. Adding the successor edge to each tile record took 535 versus 533. Testing negative slack separately took 551 versus 552. These direct comparisons were 11 sweeps each.

The four revision experiment files replace historical choose.py, compact.py, encoding.py and frontier.py in lab to stay within twelve files. Their earlier versions are available at e2a155b. Run the experiments from the root with the same flags and input directories as the solver. MODE values exit, sized, packed, exact and palette select lab/pages.py variants. The palette requires `"$PY" lab/pack.py .work/palette.txt palette 01256.delta 37abe.delta 489cd.delta 01234.delta 589cd.delta 67abe.delta`. CHECKS selects the number of intermediate tests in lab/pairs.py, CHUNK selects the batch size in lab/chunks.py, and UPDATE selects delta, skip or rank in lab/updates.py. Rank reads the output of tests/corpus.py on standard input. The other experiment files read the unmodified shipped tables.

## Revision 2 final results

After fixing the program, the new independent seed 8268513 produced 360 distinct boards, 32 at distances 55–60. There were no exact repeats of earlier public, training or reserved cases. One was a transpose of a training case. We retained the preselected sample intact. The final program passed all original 18,978 cases plus those 360 new cases twice, with byte-identical output and no oracle differences. The new verification run had a peak plain wall time of 0.4111 s. The earlier 120/184-bit prototype once took 0.746 s on a crowded machine. The ten heaviest training files by expansion count were repeated nine times in a paired test of that prototype, reaching 0.319 s.

All final comparisons use e2a155b with its own table and the same Python. Measurements are net CPU ms per file. The intervals are 95% Student intervals over entire sweeps, including the subtraction of a neighboring empty process. The paired column measures V1 minus V2 in the same sweep. It is the relevant interval when host speeds change. The reserved data was used only for final evaluation.

| Environment and cases | Sweeps | V1 | V2 | Paired saving | Peak V2 wall ms |
|---|---:|---:|---:|---:|---:|
| Plain public | 31 | 109.630 ± 5.898 | 92.843 ± 3.331 | 16.787 ± 3.169 | 324.79 |
| Plain practice | 31 | 133.546 ± 7.214 | 118.548 ± 4.048 | 14.998 ± 4.172 | 253.33 |
| Plain new reserved | 11 | 90.232 ± 5.557 | 76.866 ± 3.407 | 13.366 ± 2.897 | 250.79 |
| Plain old reserved | 11 | 92.172 ± 4.005 | 79.098 ± 2.934 | 13.074 ± 2.028 | 217.42 |
| Plain training | 11 | 99.428 ± 10.994 | 84.564 ± 8.194 | 14.863 ± 2.830 | 436.02 |
| gVisor public | 61 | 142.763 ± 4.276 | 108.337 ± 3.494 | 34.426 ± 3.100 | 567.43 |
| gVisor new reserved | 11 | 122.697 ± 4.712 | 91.212 ± 2.755 | 31.485 ± 3.145 | 370.09 |
| gVisor old reserved | 11 | 121.364 ± 3.823 | 94.364 ± 5.844 | 27.000 ± 3.511 | 475.38 |
| gVisor training | 5 | 156.680 ± 84.625 | 120.144 ± 61.212 | 36.536 ± 24.640 | 788.07 |

tests/heat.py measures the child CPU clock inside runsc, alternating order and checking both programs' output against each other and the oracle. The public CPU saving was 24.1%, and the new reserved saving 25.7%. The supplied gm.py separately measured 1,451 versus 1,124 ms over the seven public files, a 22.5% reduction across 41 sweeps. Both comfortably pass the local 12% criterion. Neither establishes any time or placing on the remote graders. The 0.5 s local wall guard held for the final plain runs but was exceeded in some sandbox runs. No final measured case reached the official 1.92 s cap.

The nine paired plain sweeps next to gm.py measured 871.3 vs 753.2 ms total public CPU, including 119.0 vs 78.1 ms of gross system CPU. Gross minor page faults for V1 in public order were 3565, 3571, 4206, 4518, 4272, 4387, 5789. V2 used 1731, 1736, 2224, 2526, 2221, 2300, 3601. The empty process incurred 835–836. To repeat, run `taskset -c 3 "$PY" tests/faults.py 9 .work/v1/main.py main.py`.

### Revision 2 attribution

A separate 21-sweep run of tests/split.py on the seven public files measured the following gross CPU components in milliseconds. Its wrapper flushes the probe report and mirrors the immediate exit of V2. The last column includes every phase. Use the uninstrumented results for comparisons with the contest.

| Program | Start | Compile and imports | Tables and setup | Search | I/O | Exit | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| V1 | 16.329 | 3.838 | 17.805 | 99.009 | 0.536 | 8.480 | 145.998 |
| V2 | 16.446 | 3.788 | 8.948 | 95.289 | 0.526 | 1.479 | 126.476 |
| Null probe | 16.266 | 0 | 0 | 0 | 0.007 | 4.559 | 20.832 |

In-process medians with tests/profile.py measured 25,299 expansions per public file at 3,801 ns each for V2 and 25,309 at 4,272 ns each for V1. The new reserved files averaged 22,150 at 3,738 ns each and 22,162 at 3,684 ns each, respectively. The main benefit is reduced memory traffic, setup and shutdown. The final forced slide saves one expansion per nontrivial puzzle.

The following public profile gives expansions / nanoseconds per expansion using eleven solves per board. A dash marks no expansion. Running `"$PY" tests/profile.py main.py 5 finalset 30` prints the new reserved per-board breakdown.

| Board | ex1 | ex2 | p1 | p2 | p3 | p4 | p5 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8/3512 | 0/— | 3121/3348 | 45/2244 | 773/3837 | 866/4340 | 400/3098 |
| 2 | | 0/— | 3538/3394 | 3136/3549 | 207/2864 | 359/3220 | 3072/3390 |
| 3 | | 2/7750 | 505/3107 | 1551/3329 | 555/3213 | 1272/3363 | 209/2533 |
| 4 | | 5/4280 | 6071/3183 | 10932/3921 | 155/2730 | 5147/4187 | 1087/3298 |
| 5 | | 7/3557 | 5344/3707 | 1320/3626 | 8180/3555 | 3541/3848 | 2332/4002 |
| 6 | | 12/3217 | 474/3002 | 2793/3550 | 1123/3819 | 440/3018 | 858/3258 |
| 7 | | 12/3133 | 6849/4102 | 744/3488 | 4543/3797 | 2175/3352 | 2485/3331 |
| 8 | | 50/2990 | 1798/4011 | 811/3535 | 1189/3583 | 758/3144 | 630/3145 |
| 9 | | 17/2729 | 1195/3337 | 1329/3346 | 3342/3862 | 2923/3619 | 77/2338 |
| 10 | | 20/2610 | 2076/3358 | 5580/3802 | 1270/3582 | 9758/3931 | 6053/4181 |
| 11 | | 41/3027 | | 264/2676 | 1571/3388 | 1066/3863 | 6648/4120 |
| 12 | | 71/2727 | | 7509/3715 | 3666/3376 | 2745/3581 | 22311/4529 |
| 13 | | | | 384/3502 | | | 5693/3566 |
