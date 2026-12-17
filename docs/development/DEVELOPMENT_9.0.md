<div align="center">

<picture><source media="(prefers-color-scheme: dark)" srcset="../images/logo_mark_dark.svg"><img src="../images/logo_mark.svg" alt="Triumviratus" width="130"></picture>

# Triumviratus 9.0: development log

**Closed on 16 December 2026.** Speed of 9.0 against 8.1, the search changes, the audit fixes and the release tests;
the work that follows is in [DEVELOPMENT_9.1](https://github.com/Tors3/Triumviratus/blob/dev/docs/development/DEVELOPMENT_9.1.md) (branch `dev`)

**by Francesco Torsello**

<sub>in collaboration with Maurizio Platino</sub>

</div>

---

<div align="center">

[Speed against 8.1](#1-speed-against-81) · [How it is measured](#11-how-it-is-measured) ·
[Results](#12-results) · [Speed changes of 22 November](#13-speed-changes-of-22-november-2026) ·
[Search changes](#2-search-changes) · [Audit fixes](#3-correctness-fixes-of-the-25-november-2026-audit) ·
[Release](#4-release)

</div>

---

## 1. Speed against 8.1

### 1.1 How it is measured

**Hardware counters.** Windows `xperf` reads the performance counters of the CPU for the search thread of each
engine: instructions retired, cycles, branch mispredictions. Each engine searches the same positions to the same
fixed node count, so the result is a cost **per node**. Instructions per node do not depend on the load of the
machine; cycles per node do, a little, and that part is controlled by an **A/A pair**: two identical copies of one
executable in the same capture. Their difference is the noise floor of that capture.

**Workload.** 30 middlegame positions and 30 endgame positions, 400,000 nodes each, one search thread, Hash 16 MB,
the engine pinned to one core. Every round runs all engines once, in alternating order.

**Machines.**

| machine | CPU | variant | core | large pages | rounds |
|---|---|---|---|---|---:|
| Xeon | Intel Xeon Gold 6138 (Skylake-SP), 2 sockets | `avx512` | socket 0, cpu 2 (memory on node 0) | on | 3 |
| Zen 4 | AMD Ryzen 7 8845HS, laptop on AC power, Performance mode | `avx512icl` | cpu 2 | as the account allows | 8 |

**Engines.** Each with its own embedded network.

| engine | network | what it is |
|---|---|---|
| 8.1 | Consilium Plebis | the official `Triumviratus_8.1_windows_universal.exe` (sha256 `62d5604c…`), which picks the variant of the CPU |
| 9.0 | Lex Hortensia | branch `dev`, commit `c3874c9`, with the Lex Hortensia network embedded |
| 9.0, copy | Lex Hortensia | the A/A control |

The 9.0 build uses the release chain (`source/universal/build_variants.ps1`): deterministic PGO on the CPU that runs
the build, LLVM 23.1.4, MSVC 14.44.35207, Windows SDK 10.0.26100.0. It is checked with `bench` before it is measured:
309144 nodes.

### 1.2 Results

Measured on 22 November 2026.

| cycles per node | Xeon middlegame | Xeon endgame | Zen 4 middlegame | Zen 4 endgame |
|---|---:|---:|---:|---:|
| 8.1 | 3,694 | 3,505 | 3,466 | 3,321 |
| **9.0** | **3,591 (−2.8%)** | **3,394 (−3.2%)** | **3,329 (−4.0%)** | **3,209 (−3.4%)** |
| 9.0, copy (A/A) | 3,592 (−2.8%) | 3,399 (−3.0%) | 3,326 (−4.1%) | 3,185 (−4.1%) |

| per node | Xeon middlegame | Xeon endgame | Zen 4 middlegame | Zen 4 endgame |
|---|---:|---:|---:|---:|
| instructions, 8.1 | 5,492 | 5,154 | 5,121 | 4,799 |
| instructions, 9.0 | 5,729 (+4.3%) | 5,335 (+3.5%) | 5,256 (+2.6%) | 4,880 (+1.7%) |
| branch mispredictions, 8.1 | 28.4 | 29.1 | 20.8 | 21.2 |
| branch mispredictions, 9.0 | 26.9 (−5.2%) | 28.0 (−3.8%) | 19.4 (−6.5%) | 20.4 (−3.6%) |

**9.0 needs 3 to 4% fewer cycles per node than 8.1 on both machines**, although it executes 2 to 4% more
instructions: it mispredicts fewer branches and retires more instructions per cycle (Xeon middlegame: IPC 1.49 for
8.1, 1.60 for 9.0). The A/A pair agrees within 0.2% on the Xeon and within 0.8% on the Zen 4.

The extra instructions come in part from the network. The first layer skips groups of four inputs that are all zero;
counted over `bench` with a diagnostic build (`-DCN_PROF`), Lex Hortensia leaves **124.0 of 256 groups non-zero per
evaluation**, against 96.9 for its distilled starting point (the network the dev branch embedded before the training
ended). The forward pass costs 11% more per evaluation with the trained network, about 0.8% of the cost of a node.

### 1.3 Speed changes of 22 November 2026

Three changes were kept; none alters the search tree (same `bench`). Measured with the same method, each against
the build without it:

| change | Xeon middlegame | Xeon endgame | Zen 4 middlegame | Zen 4 endgame |
|---|---:|---:|---:|---:|
| tile loops of the accumulator update fully unrolled, tile functions always inlined | −0.18% | +0.03% | −0.12% | −0.10% |
| correction history read before the hash probe in the main search | −0.60% | −0.76% | −0.54% | −1.19% |
| the two together | −0.57% | −0.54% | −0.30% (1) | −1.00% |
| the same order in quiescence | +0.14% | +0.21% | −1.32% | −1.25% |

(1) Against the A/A copy: in that capture the first copy of the reference build ran 1.0% slower than the second.

Two more changes help one machine and cost the other, so each is on only in the variant where it was measured to
help. The table gives both machines; the cell of the variant that keeps the change is in bold.

| change | variant where on | Xeon middlegame | Xeon endgame | Zen 4 middlegame | Zen 4 endgame |
|---|---|---:|---:|---:|---:|
| the make saves the board before the move, the accumulator catch-up starts from it | `avx512` | **−0.27%** | **−0.47%** | +0.34% | +1.03% |
| prefetch of the hash entry of the next move | `avx512icl` on AMD | +0.9% | +0.7% | **−1.2%** | **−1.6%** |

The Xeon figures come from 6 rounds, the Zen 4 figures from 12; the A/A pairs agree within 0.3%. These two changes
came after the measurement of section 1.2, so they are not in its 9.0 numbers. The Intel processors that run the
`avx512icl` variant (Ice Lake, Sapphire Rapids) are not measured and keep the prefetch off.

Two more were measured and dropped: accumulator tiles of 8 registers instead of 16 (slower on the Xeon, and on the
Zen 4 once the changes above were in), and a bitset of the non-zero groups in the AVX2 forward pass (+2.7% cycles).

### 1.4 Speed change of 27 November 2026

The evaluation asked for the pawn-king cache entry at every call, although the subnetwork reads it only without rooks
and queens and with at most one minor piece; it now asks only there, and the PSQT of the stack state is taken at the
start of the call, so that its table reads overlap the accumulator work. Same values (`bench` unchanged), 6 rounds
against an identical copy of the base:

| | Xeon middlegame | Xeon endgame | Zen 4 middlegame | Zen 4 endgame |
|---|---:|---:|---:|---:|
| pawn-king prefetch only where read, PSQT first | −0.47% | −0.53% | −0.89% / −0.12% | −0.37% / −1.34% |

(two Zen 4 captures). Measured with it and dropped: the whole HalfKA rows of the last move asked for before the threat
catch-up (+0.7% to +2.4% on both machines), and the first-layer inputs of each perspective made right after its
accumulator update (Zen 4 between −0.7% and +0.9% from one capture to the next, Xeon +0.3% / +0.4%).

## 2. Search changes

### 2.1 Two search levers of 24 November 2026

Two changes to the search went in together, each tested alone first, none negative.

- **In check every legal reply is searched.** The move gates no longer skip evasions. The capture gate read there a
  static evaluation copied from two plies back.
- **Reverse futility goes up to 4 plies past its depth limit.** There its cut must be confirmed by a null-window
  quiescence search at beta. Not in mate hunts.

Bundle SPRT against the tree before: +1.17 ± 1.89 Elo over 32,052 games (8+0.08, UHO openings, [−1, 2]). Bench
309144 → 271761.

**Still to check at a long time control.** The second change only acts at remaining depths 19 to 22. At 8+0.08 such
nodes are rare (the bench is the same with and without it), so the short SPRT measured mostly the first change. An
SPRT at 40+0.4 of the second change alone, with the first on both sides, decides whether it stays.

### 2.2 The correction from the opponent's plan (`CorrContOppW`), 24 November 2026

The correction of the static evaluation reads continuation tables keyed by pairs of moves. The ones in use pair one of
our moves with the opponent's answer. `CorrContOppW`, the author's idea of 6 October 2026, adds the pair of the
opponent's two last moves (three plies back and one ply back), a fragment of the opponent's plan. On 8.0 it lost
(−5.2 ± 12.7 over 742 games at weight 4011, −4.8 ± 8.7 over 1,806 at 8000) and stayed off. With Lex Hortensia it holds.

SPRT at weight 8000 against off: +2.70 ± 2.15 Elo over 24,698 games (8+0.08, UHO openings, [−1, 2], H1). Bench
271761 → 302771. The weight stays a parameter, for the SPSA of the correction block that follows the single tests of
its two extensions (the opponent's plan over three moves, our own two last moves) and of the long-term plan in the
reduction, all written and off.

### 2.3 Nine late-move-reduction terms, 25 November 2026

Nine terms of the late-move reduction, written on 18 November 2026 (9.0 plan, groups S3, S7 and S8) and tuned
together by one SPSA (up to iteration ~1328 of 1500; the vector is the mean of iterations 1261-1309), in 1/1024 ply,
positive meaning less reduction:

| term | where it acts | value |
|---|---|---:|
| `LmrImpSlope` | the improvement of the static evaluation (times improvement / 64) | 74 |
| `LmrTtNone` | no hash value at the node | 197 |
| `LmrTtDeep` | a hash entry at least as deep as the node | 200 |
| `LmrFewMoves` | quiet moves when the node has few moves (times max(0, 30 − moves) / 16) | 32 |
| `LmrCheckLess` | checking moves | −68 |
| `LmrCutEarly` | cut nodes, move number up to 5 | 296 |
| `LmrCutCuts` | cut nodes whose child had three or more cutoffs | 80 |
| `LmrCutEnd` | cut nodes in the endgame band | −47 |
| `RootAltLmr` | root moves 2 and 3 of the previous iteration's order | −481 |

SPRT of the vector against all terms at zero, in four parts pooled (10+0.1, UHO openings, [−1, 2]): +1.40 ± 1.93 Elo
over 30,268 games, LLR +1.76 of 2.94; it was accepted at 30,000 games without the LLR closing. Bench 302771 →
168444 (with the nine terms at zero the bench is 302771 again). The terms stay parameters for later tuning.

### 2.4 HistGrad removed, 27 November 2026

`HistGrad` (8.1, adopted at +0.90 ± 3.41 Elo) scaled the quiet history updates by the gradient of a softmax over the
ordering scores of the moves involved. A comparison of the learning code with the current reference engines showed it
as the main extra cost of the updates, and the instruction counters confirmed it: with `HistGradMix` at 0 the Xeon
(PGO avx512, 6 rounds, identical copy of the base at −0.04% / −0.06%) spent 1.05% fewer cycles per node in the
middlegame and 1.14% fewer in endgames (instructions −0.41% / −0.87%, branch misses −1.28% / −1.74%). It was
removed as a simplification: the updates are those it gave at 0, and the two parameters, the softmax and the
ordering scores the node kept for it are gone. Bench 333951 → 356977.

### 2.5 The correction block retuned, 28 November 2026

One SPSA over the 24 levers of the correction histories (9.0 plan s.17): the weights of the pawn, minor-piece,
non-pawn and continuation tables, their update steps, the learning weight and the caps of the bonus, the bonus of the
singular multi-cut, the per-expert gravity and the divisor of the correction. 3,000 iterations at 8+0.08 without
hyper-threading; the vector is the tail mean over the last 750 iterations, rounded, with every lever taken, also
those that moved little. The largest moves: `CorrPawnW` 15562 → 14426, `CorrMinorW` 9744 → 9165, `CorrSingMul`
180 → 169, `CorrPawnUpd` 128 → 122, `CorrCont6Upd` 35 → 38; the full list is in the history block of
`search/01_params.inc`.

The vector was tested by SPRT against the previous values, with the binary and the conditions of the SPSA, and
adopted with no loss shown. Since the correction gravities are no longer 1024, the release keeps the folded gravity
path for the other tables only (`kGravFlat`, `search/09_history.inc`). Bench 356977 → 144373.

### 2.6 No singular extension in decided positions (`SingDecided`), 29 November 2026

Once the root score of the line being searched is decided by at least 1500 in absolute value, the singular move is no
longer extended; the multi-cut and the negative extensions stay. In a won or lost ending the extensions only push the
line deeper: the selective depth grows and the nominal depth does not. The lever acts only in decided positions, so
its SPRT against the previous behaviour was played where it acts: an endgame book of 12 to 18 pieces without draw
adjudication, 10+0.1, [−1, 2]. Both sockets leaned the same way; the test was stopped before the LLR closed and the
lever was adopted with no loss shown. The threshold stays a parameter for later tuning. Bench 144373 → 142488.

### 2.7 Root budget for forcing sacrifices (`RootBudget`), 29 November 2026

At the root, the moves after the best line are searched with the window of the best line, as a test "is this move
better?". Under such a window every node below a sacrifice is far below alpha, and the pruning rules cut the quiet moves
that carry the attack, so a forced mate behind a sacrifice can stay invisible at any depth: the mate in 10 of
`8/6Qp/p5pP/P2n4/8/5p2/p2K1P2/1k2Bb2 w` (1.Qa1+) stays 0.00 without the change. With `RootBudget`, after each
iteration the main thread searches the checking sacrifices against a king with at most one safe square in their own
right, with the full window and two plies below the iteration, within a small share of its nodes (a larger one where
the best line is level). A cap per scan stops a scan once it has used its share, on the main thread only, so one deep
line can no longer take most of a search; a stopped scan is never promoted, and a promoted move must beat the best line
again in a search at the full depth unless it mates. The change was measured neutral in Elo in games and is included
for correctness. The options stay. Bench 142488 → 136086.

### 2.8 Deeper history updates after a surprise, 30 November 2026

When a node finds its best move, the histories reward that move and penalise the moves tried before it, by amounts
that grow with the depth of the node. If the static evaluation of the node, out of check, was at or below the value the
search found, the network did not see the result coming: the best move carries information the evaluation lacked. Such
updates are now made as from one ply deeper. The idea is in use in several engines. In the SPRT against the previous
behaviour (UHO, 8+0.08, [−1, 2]) both sockets leaned positive; the expected gain is below what the test can separate
from zero, and the change was adopted without the LLR closing. The margin of the test (`LearnSurpriseM`, 0) stays a
parameter for later tuning. Bench 136086 → 269934.

Two speed changes of the same day leave the tree unchanged. The repetition tests read one reversible window kept by the
make and the null move, instead of three minima at every node; on AVX2 the slider records take 32 bytes instead of 64,
with the slider's bit in place of twice the bit and its byte reversal computed (the lines never hold the slider's
square, so the borrow is the same). Both were measured with hardware counters on the Xeon and the Zen 4: the AVX2
records are faster on the Xeon and level on the Zen 4, the window is level on both with fewer instructions.

### 2.9 Continuation correction shared by the threads, 11 December 2026

The correction of the static evaluation keyed by the moves two and four plies back was the last correction table each
thread kept for itself; the pawn, minor-piece and non-pawn corrections were already shared by the threads of a NUMA
node. With several threads it is now shared in the same way, so what one thread learns about the errors of the
evaluation is read by the others. With one thread nothing changes. The idea is in use in several engines. In self-play
at 8 threads (UHO, 2+0.02, [−1, 2]) it gained +3.29 ± 2.72 Elo over 15,002 games, with both sockets positive; the
test was stopped at that count and the change adopted. The option of the test (`SmpContCorr`) is retired. Bench
unchanged (269934).

### 2.10 Inactive levers removed, 11 December 2026

The development builds carried every lever ever written, most of them off: options at 0 whose code no game reached.
The release compiled them away, but they made up a large part of the source and of the option list. About three
hundred search parameters that were off by default were removed with their code and the state they kept (tables,
fields of the node and of the frame, helper functions, measurement builds): ordering terms, pruning and reduction
terms per node type or per expert, the long time-control offsets, the contempt family, the long-term plan, the
threat-context history, several correction tables and the multithread variants that were tested and not adopted.
The levers waiting for a tuning run (the futility by move class, the S4 and S5 terms, the R13 reduction table,
`CorrRefresh`, `AuditTtNone`, `TmCplxScale`), the analysis and Pos Solver features and the levers of Consilium Plebis
stay. The search is unchanged: the bench is the same in play (269934), in analysis mode and with the Pos Solver
components on, and the option list of a development build goes from 1,418 to about 1,110 entries.

### 2.11 Levers of Consilium Plebis under review, from 13 December 2026

The levers written for Consilium Plebis read its experts and its pawn-king subnetwork, and they still work with Lex
Hortensia, which has the same parts. They are being reviewed group by group: each lever is tested with the current
network and is then adopted, removed or kept off for later. The regime-gated scales of the ordering terms
(`C2OrdReg` and the per-expert scales) were removed first, since most of the terms they scaled were already gone, and
the pawn-king levers were given generic names (`PkStale`, `PkRed`, `PkVol`, `PkOrder`, `PkScale`). The first of them
tested, a quiet history keyed by the signs of the pawn-king outputs (`PkHistW`), was level in self-play at two
weights and is removed with its table and its options. The second, an ordering term for quiet pawn and king moves
from the change they make to the pawn-king contribution (`PkOrder`), lost clearly in self-play and is removed; with
it the quiet scores of the vector builds no longer need the scalar fallback. `PkStale`, which at shallow nodes
reused the last pawn-king outputs instead of computing them, had been closed as neutral in October; with Lex
Hortensia the subnetwork runs only in near-pawn endgames, so it is removed without a new test. Bench unchanged
(269934). A smaller reduction for pawn and king moves that change the pawn-king contribution (`PkVol`) was level in
self-play at a short and at a longer time control, and lost at a larger value; its signed form (`PkRed`), alone on
Consilium Plebis and together with `PkVol` here, also lost. Both stay in the code, off, with their bound `PkScale`,
for a later joint tuning.

The per-expert offsets of the piece values (`C2Val`, a value per piece type for each expert, added to the base
values that the exchange evaluation, the futility margins and the capture order read) are renamed `ExpVal` and cut to
the six experts of Lex Hortensia. Its router reads only the opponent's non-pawn material, so a piece's expert is set by
its owner's pieces (none or a lone minor, a lone rook, minors with at most one rook, a lone queen, two rooks, a queen
with other pieces); the 10 offsets for a piece its owner cannot hold in that band are dropped, which leaves 20. They
are all 0, so the tree is unchanged. Three self-play tests of reasoned offsets were then neutral: pawns worth more
when their side has a lone minor, rook or queen; bishops above knights when their side has few pieces; minors above
rooks when their side has a queen and other pieces. The offsets, their options and the tables of the thread that held
them are removed, and every build reads one table of piece values. The release already read its constant tables with
the offsets at 0, so the tree and the speed of the release are unchanged (bench 269934).

The cells, the expert of the side to move times a pawn-structure class (few pawns, closed, a passed pawn, normal),
carry offsets for seven pruning and reduction rules. They are renamed `Cell` and cut to the six experts of Lex
Hortensia, 24 cells and 168 offsets, all 0. The switch `C2Cells`, which made the per-band tables read a slot chosen by
the cell through a map built from the routing of Consilium Plebis, is removed with its map. Bench unchanged.
Four self-play tests of reasoned offsets followed. A smaller late-move reduction in endgames with few pawns lost; a
larger one in closed positions and a wider reverse-futility margin with a passed pawn on the board were neutral. A
higher null-move floor in endgames with few pawns, when the opponent holds at most minors and one rook, came out
slightly above zero on both sockets of the endgame test and is adopted (`CellNmp00`, `CellNmp10`, `CellNmp20` at 60):
fewer null moves where zugzwang is likely. The node now computes its cell. Bench 172532.

Four more cell tests followed, each against all other offsets at 0. A larger futility margin and a razoring margin in
endgames with few pawns were level, both on the endgame book; a larger ProbCut margin with a passed pawn on the board
leaned slightly positive on both sockets without separating from zero. Played together with the closed-position
reduction above, the ProbCut margin lost (−3.68 ± 3.07 over 11,986 games), so the small leans of the single tests were
noise. The cells keep only the adopted null-move floor.

The evaluation scales per expert (`C2EvalExp`) and the endgame-conversion terms were cut to the six experts of Lex
Hortensia as well (`C2ConvExpMax` 5 = every expert); all of them are 0 by default, so the tree is unchanged (bench
172532, analysis 399907). The conversion levers (`C2ConvRoot`, `C2ConvOrder`, `C2ConvRed`: a decision at the root,
an ordering bonus and a smaller reduction for the moves that convert) were level together in self-play, as on
Consilium Plebis, and an ordering bonus for captures that change the expert of either side (`C2SwitchOrder`) was level
as well. Both stay off. The review of the remaining groups goes on with 9.1.

## 4. Release

The tests of 9.0 were closed on 16 December 2026. 9.0 is dev 2c3dce9 (the search of 79ca0cc with its version
string), `bench` 172532. Against the official `Triumviratus_8.1_windows_universal.exe`, on the Xeon with the AVX-512
build of the release chain (PGO recorded on that CPU), UHO 2024 openings with adjudication, one thread, Hash 64:

| time control | games | Elo (9.0) |
|---|---:|---:|
| 20+0.2 | 4,090 | +14.45 ± 5.02 |
| 60+0.6 | 1,380 | +13.60 ± 8.12 |

At 60+0.6, 9.0 lost no opening pair (0 / 110 / 416 / 164 / 0).

## 3. Correctness fixes of the 25 November 2026 audit

A code audit of dev 223220b (search, quiescence, histories, move ordering, hash table, the network's incremental state,
time management) found the defects below. Every fix in 3.1 keeps the search identical where the defect does not occur:
bench 168444 in dev and release builds, the same node counts on 200 positions at a fixed depth, perft, perft960,
tdperft and nnperft. The changes that alter the tree are in 3.2, behind options that are off by default.

### 3.1 Fixes (always on)

| defect | effect | evidence | fix |
|---|---|---|---|
| ProbCut stored the result of a verification search that the stop flag had cut short | after a stop every child returns the draw score; ProbCut wrote it as a lower bound (0 or ±1) into the hash table, which is kept between moves, so the next search could cut on a false value | 11 such entries in 480 fixed-node searches, at verified depths up to 10 | no store and no return after the stop (`capture_probe_search`) |
| The singular (exclusion) search also learned after a stop | the draw score of a stopped search could extend, cut, or teach the correction tables through `on_multi_cut` | by reading (same mechanism) | return at once after the stop (`singular_probe`) |
| Torn hash entries with several threads | two threads storing the same position with data words that differ only in their low 16 bits (the low bits of the move) could leave an entry that still passed the tag check, with a meaningless static evaluation | by the bit layout | the low 16 bits of the data word also enter the tag check (`tt_bind`, all 14 sites including the vector probes); xperf cost +0.25% / −0.18% cycles per node (avx512, middlegame / endgames) and +0.16% / +0.39% (avx2) |
| Chess960 castling where the king jumps over its own rook (e.g. Kd1–g1 with Re1–f1) | the fast incremental update of castling skipped slider lines that the jumped rook still blocked: the opponent's accumulator kept or lost a threat feature | nnperft 3 on `6k1/8/8/8/8/8/8/R2KR2Q w KQ - 0 1`: 72 wrong evaluations, now 0 | the fast path only when the rook is not between the king's squares |
| Mate-hunt mode switched on by a sentinel score | under MultiPV a secondary line that failed low keeps −infinity as its score, and its absolute value passed `HuntScore` | node counts at MultiPV 2 depended on `HuntDepth` (536,402 against 688,758); now the same | an unknown root score counts as 0 |
| En passant square from a FEN without a pawn to capture | `4k3/8/8/4P3/8/8/8/4K3 w - d6 0 1` was played e5d6, removing a pawn that was not there | reproduced | the square needs the opponent's pawn on the square it reached and the passed and start squares empty |
| Time: `go movetime` ignored the Move Overhead | the answer came after the full movetime plus stopping and printing | 299 ms for movetime 300 with overhead 30, now 270 ms | the overhead is taken off movetime |
| Time: only the opponent's clock given | the search had no limit | no answer in 30 s; now 971 ms with a 1 s increment | our increment, or 1 ms |
| Time: clocks above 2^31 ms, negative movestogo | the value wrapped to a negative number: an instant move | reproduced | values read as 64-bit and clamped |
| Time: `go` sent while a search still ran | the limits were rewritten under the running search | by reading | the running search is stopped and joined first |
| Time: a search stopped before its first iteration | its −infinity root score became the "previous score" and cut the next move's time by about a third | by reading | the previous score is kept only when known |
| Root evaluations before the network sync | `C2ConvRoot` and the analysis gold facts evaluated the root with the previous search's accumulators | by reading (both off in games) | `nn_root_sync` at the start of `deepen` |
| A repetition at the maximum ply | scored as the static evaluation instead of a draw | by reading | the draw comes first |
| Defects reachable only with option values inside their ranges (they matter for SPSA runs) | the 8-bit depth field of the hash table wrapped to ~255 for a negative ProbCut depth; an int overflow in the prior-move reward; depth 0 and an out-of-bounds read with `PriorRedMinDepth` 1; inexact low-ply reciprocal above `HistLimQuiet` 10,000; 0/0 in the time interpolation when two ends are equal | by reading and arithmetic | depth clamped, 64-bit products, ranges narrowed, the division guarded |
| `TRIUMV_VERIFY_LEGAL` (verification builds) | reported every Chess960 castling as a false legality error | 276 of 400 positions | Chess960 castling excluded, as in the normal path |

### 3.2 Changes of the tree, off by default (`Audit*` options, each needs its own SPRT)

| option | defect | bench when on |
|---|---|---:|
| `AuditEvalNone` | a node in check takes the static evaluation of two plies back, and at plies 0–1 that frame lies before the root with VAL_NONE (32001): in its children the hindsight depth steps fired always, and `improving` and the `LmrGap` term saturated (every check given by a root move) | 194598 |
| `AuditTtNone` | the `LmrTtPvAlpha` reduction term read "hash value above alpha" also for entries without a value | 245917 |
| `AuditRootCuts` (baked 26/11) | ProbCut and the hash-bound cut also ran at the root, where they ignore the root move list (searchmoves, MultiPV) | 168444 |
| `AuditPromoIdx` (baked 26/11) | after a promotion some history writers indexed the promoted piece, the readers the pawn | 333951 |

The SPRT of all fixes with the four options on against 223220b was stopped at −0.26 ± 4.60 over 5,420 games (8+0.08
and 6+0.06): the options are tested one at a time, each against the same build with the option off (3+0.03, 20+20,
Hash 64, [−1, 2]):

| option | result | decision |
|---|---|---|
| `AuditEvalNone` | −1.16 ± 3.23 over 11,418 games | stopped; to retry at a longer time control |
| `AuditRootCuts` | +1.38 ± 1.95 over 30,000 games | baked, option retired |
| `AuditTtNone` | no lean at 3+0.03 nor at 8+0.08 | kept off; retried later with a tuning of `LmrTtPvAlpha` |
| `AuditPromoIdx` | a correction (writers and readers of the histories now agree); it does not lose | baked, option retired; bench 333951 |
