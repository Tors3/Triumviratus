<div align="center">

<picture><source media="(prefers-color-scheme: dark)" srcset="../images/logo_mark_dark.svg"><img src="../images/logo_mark.svg" alt="Triumviratus" width="130"></picture>

# Triumviratus 9.1: development log

**In progress.** 9.1 starts from speed; then the cleanup after 9.0 and the list of tests that follow

**by Francesco Torsello**

<sub>in collaboration with Maurizio Platino</sub>

</div>

---

<div align="center">

[Speed first](#0-speed-first) · [Cleanup](#1-cleanup-of-16-december-2026) ·
[Corrections](#11-corrections-of-23-december-2026) · [Tests to run](#2-tests-to-run) ·
[Order](#3-order)

</div>

---

9.1 starts from 9.0 (dev 2c3dce9, `bench` 172532; see [DEVELOPMENT_9.0](DEVELOPMENT_9.0.md)). Every option still in
the development builds is either in use or listed in section 2 with the test it needs.

## 0. Speed first

The per-function profile of 9.0 (hardware counters on the Xeon and on the Zen 4) shows that most of the hot code is in
the search, not in the network: the network and the make are already cheap per node, while move generation, ordering
and history updates, the exchange evaluation, the hash table and the node bookkeeping execute many more instructions
per node than they need, at the same instructions per cycle, and the hot code is large and sparse (many
instruction-cache misses on the Zen 4). The search ideas of the last weeks of 9.0 were all level in self-play, so the
lever left is speed, and 9.1 starts from there:

- the hot path of the search made smaller and denser, rewriting whole blocks where needed: rare cases out of line, no
  duplicated inline copies of hot steps, the least work per node;
- every block rewritten from now on follows the same rule;
- a rewrite that keeps the tree is checked by `bench` and by hardware counters on both machines (release builds); one
  that changes the tree also needs an SPRT [−1, 2].

The changes and their measurements will be recorded here, as in section 1 of DEVELOPMENT_9.0.

### 0.1 Package waiting for its measurement (23 December 2026)

Written on a separate branch, not in dev yet. It keeps the tree: `bench` 172532 and the same nodes, scores and moves on
100 positions at depth 13 in avx2, avx2-nopext, avx512, avx512icl and sse41.

| change | acts on |
|---|---|
| first layer of the network without VNNI: four groups per 16-bit sum, guarded by the sum of the inputs (the pair shortcut written for the previous network is never active with Lex Hortensia, whose weights reach 127) | avx512, avx2, avx2-nopext |
| threat indices of each side in one loop; 16-bit final activations; working memory of the forward pass in a fixed place of the thread | all x86 |
| king cache in AVX2: the 64 squares compared with vectors | avx2, avx2-nopext, avxvnni |
| accumulator update in blocks | sse41 |
| search: margins computed once per node, shorter make, two missing prefetches; no reduction computed when the child is a quiescence search (9.5% of the moves searched) | all |
| large pages for the shared network | Linux, not run yet |

The idea of the guarded 16-bit sums and of the fixed working memory is known from other engines; the code and the
counts are ours. Hardware counters on the Zen 4 laptop show fewer instructions per node, but its cycles are too noisy
to decide. The package enters dev when the Xeon excludes a loss in cycles per node in every variant it runs; a part
that costs cycles is left out. A NEON version of the inference for ARM is written too and waits for a run on real
hardware.

## 1. Cleanup of 16 December 2026

Options whose tests with Lex Hortensia, or before it, were negative or showed no positive value were removed with
their code. The defaults of all removed options were 0, so the search is unchanged: same `bench` in play (172532), in
analysis mode and with the Pos Solver components on.

| removed | what it did | why |
|---|---|---|
| `CellLmr00`..`CellLmr53` (24) | reduction offset per cell (expert of the side to move × pawn class) | −512 in endgames with few pawns lost (−0.92 ± 1.04 over 30,692 games, H0); +512 in closed positions was level (+0.49 ± 2.39 over 19,086) and lost together with a ProbCut offset (−3.68 ± 3.07 over 11,986) |
| `CellRfp00`..`CellRfp53` (24) | reverse-futility multiplier offset per cell | +10 with a passed pawn on the board: −0.95 ± 2.81 over 13,946 games, below zero on both sockets |
| `C2HoldDepth`, `C2HoldQs`, `C2HoldDist` | a child kept its parent's experts, so the accumulator was updated instead of refreshed | closed negative on 29 October 2026: at fixed nodes −10.25 ± 8.60, the quality lost per node far above the ~3% of speed gained; removed with the `nn_hold` fields of the frame and of the thread |
| `C2Rfp6`, `C2Rfp7`, `C2Fut6`, `C2Fut7`, `C2Lmr6`, `C2Lmr7`, `C2Nmp6`, `C2Nmp7` | margins of experts 6 and 7 | Lex Hortensia has six experts (0–5): these slots were never read |

The cells keep four families: quiet futility, null-move floor (the adopted `CellNmp00/10/20` = 60), razoring and
ProbCut, plus the move count.

### 1.1 Corrections of 23 December 2026

Found while checking the package of section 0.1; none of them changes `bench` (172532).

| correction | effect |
|---|---|
| Chess960: a castling that leaves the king on its square takes the refresh of the accumulator | with AVX2 such a move spoiled an entry of the king cache, and later evaluations read it: 1,934 wrong evaluations out of 387,424 on ten Chess960 positions, now 0. The code is the same in 9.0; standard chess is not affected. New check: `build/chess960_eval.py` |
| FEN: the halfmove clock is limited to 100; positions with more than 16 pieces of one side or with a pawn on the first or last rank are refused | a huge clock crashed the engine |
| `pr_bench.yml` reads the network of `release.json` | the pull request check still downloaded the network of 8.1 |

Known and still to be corrected:

| defect | where it shows |
|---|---|
| root tablebases are not used while pondering, in infinite analysis, with MultiPV or `searchmoves`, or with the WDL files alone | slower wins in tablebase endgames |
| time per move at controls by cycles without increment: too much in the first moves, seconds left for the last ones | 40 moves in 15 minutes without increment; needs an SPRT at such a control |
| `NumaSpread` uses only part of a socket with more than 64 logical processors | large servers on Windows |
| the draw with the wrong bishop and a rook pawn is scored as a win | endgames without tablebases; a rule is written, to be checked against the tablebases and by an SPRT |

## 2. Tests to run

Each lever below is off (0) unless noted. "SPRT" = a single test against the build without it, [−1, 2], on the book
that matches where the lever acts (endgame book without adjudication for endgame levers, UHO with adjudication
otherwise). "SPSA" = tuned in a block, then the final vector tested by its own SPRT in the SPSA's conditions.

### 2.1 Levers of Consilium Plebis not yet tested with Lex Hortensia (single SPRTs)

| lever | what it does |
|---|---|
| `C2SwitchRed` | less reduction for a capture or promotion that changes the expert of either side |
| `C2SwitchQs` | the same moves kept in quiescence by a wider margin |
| `C2AsymRfp`, `C2AsymLmr` | reverse-futility and reduction offsets when the two sides use different experts |
| `C2ImbBehind`, `C2ImbBehindLmp`, `C2ImbAhead`, `C2ImbAheadNmp` (with `C2ImbGap`, `C2ImbEval`) | material imbalance read from the two experts: checks and losing captures reduced less and more moves searched when behind; a relaxed exchange test and a lower null-move floor when ahead |
| `C2SameRegImp` | the improving and opponent-worse comparisons only within one pair of experts |
| `C2SettleHorizon` | an expert-changing capture that would drop into quiescence gets one more ply, once per line |
| `C2PawnHist` | the pawn history keyed by the experts |
| `CellLmp00`..`CellLmp53` | move-count offset per cell, never measured |

### 2.2 Levers tested level with Lex Hortensia (kept for tuning)

| lever | result | next |
|---|---|---|
| `CellFut` (futility, endgames with few pawns, +40) | −0.10 ± 1.78 over 10,832 | cells SPSA |
| `CellRaz` (razoring, endgames with few pawns, +200) | −0.07 ± 1.83 over 10,554 | cells SPSA |
| `CellPcut` (ProbCut with a passed pawn, +40) | +0.79 ± 2.81 over 14,072 | cells SPSA |
| `C2ConvRoot` 2, `C2ConvOrder` 2048, `C2ConvRed` 512 (endgame conversion in the search) | −0.47 ± 3.93 over 7,344 | conversion SPSA |
| `C2SwitchOrder` 2048 (ordering bonus for expert-changing captures) | +0.31 ± 5.05 over 4,464 | with 2.1 `C2SwitchRed` |
| `PkVol`, `PkRed`, `PkScale` (reduction from the pawn-king contribution) | `PkVol` 512 level at 8+0.08 and 20+0.2; `PkRed` and larger values lost | one joint SPSA |

### 2.3 SPSA blocks

| block | levers |
|---|---|
| Margins per expert (from 0, both signs) | `C2Rfp0..5`, `C2Fut0..5`, `C2Lmr0..5`, `C2Nmp0..5` (24), with `C2ExpSide` |
| Evaluation per expert and conversion | `C2EvalExp0..5`, `C2StmOffset`, `C2ConvW`, `C2ConvFrom`, `C2ConvCap`, `C2ConvMargin`, `C2ConvEvalW`, `C2ConvPkW`, `C2ConvEffW`, `C2ConvExpMax` |
| Cells | `CellFut`, `CellNmp`, `CellRaz`, `CellPcut`, `CellLmp` (in the cells where their tests acted first) |
| Pawn-king | `PkVol`, `PkRed`, `PkScale` |
| Pruning and reduction terms written for 9.0 | `HistFewMoves`, `HistFlat`, `RfpPk` (S4, S5); `LmrFP`, `LmrFC`, `LmrFI`, `LmrFT`, `LmrFX`, `LmrFG`, `LmrFH` and their pairs (R13); `FutThrHang`, `FutThrPlain`, `FutThrSpare` |
| Thresholds of adopted changes | `SingDecided` (1500), `LearnSurpriseM` (0), the `RootBudget` shares |

### 2.4 Single checks left from 9.0

| test | why |
|---|---|
| `RfpQsExt` 4 against 0 at 40+0.4, `EvasKeep` on both sides | the reverse-futility extension acts only at remaining depths 19–22; the short bundle SPRT of 24 November measured mostly the other change |
| `CorrRefresh` 1 against 0 | the end-of-node lesson reading the corrections as they are now; written, never tested |
| `AuditTtNone` 1 against 0, with a tuning of `LmrTtPvAlpha` | no lean at 3+0.03 nor at 8+0.08 |
| `TmCplxScale` | time scale from the position's complexity, waiting for a time-management tuning |
| `ShallowerMargin` 11 against 8 | the re-search after a reduced search loses a ply when the value beats the best one by less than this margin |
| `PriorRedHigh` 2 | one more ply when the parent move was reduced by two plies, not only from three; never tested |
| `CorrGain0` 512, endgame book without adjudication | the corrections inflate drawn endgames |
| `OptStrength` 0, `EvalComplexDiv` 60000, `TmTransMul` 0 | simplifications: three terms that may no longer be needed with Lex Hortensia |

### 2.5 New levers, to be written

Ideas already known from other engines, to be written in our form, off by default, one SPRT each, in this order.

| idea | where it would act in our tree |
|---|---|
| the rest of the node one ply shallower after a null move that failed by little | 62% of the null moves that fail |
| continuation histories damped by their sum | ordering without a hash move |
| one more ply for the reduced move that improves the static evaluation more than its siblings | 12% of the nodes with reductions |
| reduction of cut nodes that falls with the move number | cut nodes after about ten moves |
| singular extension weighted by the nodes spent | singular searches |
| multi-cut value drawn towards beta | 0.8% of the nodes |
| stop of the search decided by the majority of the threads | several threads only |

## 3. Order

1. Speed (section 0): the package of 0.1 measured on the Xeon, then the corrections left in 1.1.
2. The single SPRTs of 2.4, 2.5 and 2.1, one at a time: a lever that loses is removed, one that is level goes to its SPSA
   block, one that gains is adopted.
3. The SPSA blocks of 2.3, each closed by its own SPRT.
4. A cleanup like the one of section 1 after each group, recorded here.
