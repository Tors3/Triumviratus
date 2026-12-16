<div align="center">

<picture><source media="(prefers-color-scheme: dark)" srcset="../images/logo_mark_dark.svg"><img src="../images/logo_mark.svg" alt="Triumviratus" width="130"></picture>

# Triumviratus 9.1: development log

**In progress.** 9.1 starts from speed; then the cleanup after 9.0 and the list of tests that follow

**by Francesco Torsello**

<sub>in collaboration with Maurizio Platino</sub>

</div>

---

<div align="center">

[Speed first](#0-speed-first) · [Cleanup](#1-cleanup-of-16-december-2026) · [Tests to run](#2-tests-to-run) ·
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

## 3. Order

1. Speed (section 0).
2. The single SPRTs of 2.1 and 2.4, one at a time: a lever that loses is removed, one that is level goes to its SPSA
   block, one that gains is adopted.
3. The SPSA blocks of 2.3, each closed by its own SPRT.
4. A cleanup like the one of section 1 after each group, recorded here.
