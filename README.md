<div align="center">

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/logo_mark_dark.svg"><img src="docs/images/logo_mark.svg" alt="Triumviratus" width="150"></picture>

# Triumviratus

**A strong UCI chess engine in C++** · NNUE with material input buckets · SPSA-tuned alpha-beta search · Syzygy tablebases

[![License: GPLv3](https://img.shields.io/badge/license-GPLv3-blue.svg)](COPYING)
[![C++](https://img.shields.io/badge/language-C%2B%2B-00599C.svg)](source/)
![UCI](https://img.shields.io/badge/protocol-UCI-brightgreen.svg)
![NNUE](https://img.shields.io/badge/evaluation-NNUE-orange.svg)
[![Downloads](https://img.shields.io/github/downloads/Tors3/Triumviratus/total?label=downloads)](https://github.com/Tors3/Triumviratus/releases)

**by Francesco Torsello**

<sub>in collaboration with Maurizio Platino</sub>

**Current release: [Triumviratus 8.1](https://github.com/Tors3/Triumviratus/releases/tag/v8.1)** (November 2026) · `main`: development after 8.1

**Triumviratus is becoming a community project.** The project has a Discord server where the development is followed,
ideas are shared and contributions are discussed: to join, just contact me ([@Tors3](https://github.com/Tors3) on
GitHub). Everyone is welcome, as long as discussions stay open and respectful.

**Support Triumviratus ♥** Triumviratus is free and will stay free. Its networks learn on rented GPUs: if the engine
has given you a good game, you can help it learn the next one. Every contribution counts, even 1 €.

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/triumviratus)

**Downloads of each release**

[![9.0 pre](https://img.shields.io/github/downloads/Tors3/Triumviratus/v9.0-prerelease-20261124/total?label=v9.0%20pre)](https://github.com/Tors3/Triumviratus/releases/tag/v9.0-prerelease-20261124)
[![8.1](https://img.shields.io/github/downloads/Tors3/Triumviratus/v8.1/total?label=v8.1)](https://github.com/Tors3/Triumviratus/releases/tag/v8.1)
[![8.0](https://img.shields.io/github/downloads/Tors3/Triumviratus/v8.0/total?label=v8.0)](https://github.com/Tors3/Triumviratus/releases/tag/v8.0)
[![7.0](https://img.shields.io/github/downloads/Tors3/Triumviratus/v7.0/total?label=v7.0)](https://github.com/Tors3/Triumviratus/releases/tag/v7.0)
[![6.0](https://img.shields.io/github/downloads/Tors3/Triumviratus/v6.0/total?label=v6.0)](https://github.com/Tors3/Triumviratus/releases/tag/v6.0)
[![5.1](https://img.shields.io/github/downloads/Tors3/Triumviratus/v5.1/total?label=v5.1)](https://github.com/Tors3/Triumviratus/releases/tag/v5.1)
[![5.0](https://img.shields.io/github/downloads/Tors3/Triumviratus/v5.0/total?label=v5.0)](https://github.com/Tors3/Triumviratus/releases/tag/v5.0)
[![4.2](https://img.shields.io/github/downloads/Tors3/Triumviratus/v4.2/total?label=v4.2)](https://github.com/Tors3/Triumviratus/releases/tag/v4.2)

</div>

---

<div align="center">

[Lex Hortensia](#lex-hortensia-the-network-of-90) · [8.1](#triumviratus-81) · [8.0](#triumviratus-80) · [Rating lists](#rating-lists) · [Download](#download) · [What is new](docs/project/NOVELTIES.md) ·
[Networks](docs/networks/NETWORKS.md) · [Tests](docs/tests/) · [History](docs/project/HISTORY.md) ·
[Credits](#credits) · [License](#license)

</div>

---

## Lex Hortensia, the network of 9.0

The next network, **Lex Hortensia** (architecture `TRANN5`), is **trained and published**
([network file](https://github.com/Tors3/Triumviratus-Networks/releases/tag/lex-hortensia), 24 November 2026). It is the
default network of the `dev` branch, which will become Triumviratus 9.0. Its design comes from the lessons of
Consilium Plebis: offline studies of what its experts, PSQT and pawn blocks contribute, judged on game results, and
speed measurements of the engine. It has **six experts per side with the queen as a boundary**, feature rows of
exactly 1024 bytes with the PSQT in a 24 KB piece-square table, a pawn-king block active only in the pawn endgames,
and **32 layer stacks** chosen by piece count and by which side has a queen. The game measurements come with the 9.0
release.

<p align="center"><img src="docs/networks/next_network_design.svg" alt="Lex Hortensia architecture: six int8 HalfKA experts chosen per side by the opponent's material with the queen as a boundary, two 1024 accumulators without PSQT, a 24 KB piece-square table, a 128-unit pawn-king block active only in pawn endgames, 32 layer stacks chosen by piece count and by which side has a queen" width="100%"></p>

[Design and measurements](docs/networks/NETWORKS.md#the-next-network--future-training-direction-not-in-training-now) ·
[network file](https://github.com/Tors3/Triumviratus-Networks/releases/tag/lex-hortensia)

---

## Triumviratus 8.1

| opponent | games | conditions | Elo (Triumviratus 8.1) |
|---|---:|---|---:|
| **Triumviratus 8.0** | 2,508 | 15+0.15, UHO 2024, 1 thread, large pages | **+21.5 ± 6.7** |
| **Stockfish 19** | 8,860 | 60+0.6, UHO 2024, 1 thread, large pages | **+0.3 ± 3.3** |

All matches start from the UHO 2024 openings, with large pages enabled for both engines; without large pages
Triumviratus, whose network is larger, loses more speed than Stockfish 19. Conditions and machines:
[release notes](https://github.com/Tors3/Triumviratus/releases/tag/v8.1).

8.1 brings a new network, **Consilium Plebis**, trained from 21 to 28 October 2026: **+10.3 ± 4.3 Elo over Consilium**
with the same search at fixed nodes. Consilium chose its experts by the total piece count,
the same for both sides; Consilium Plebis gives **each side its own expert, chosen by the non-pawn material that side
is facing**, so positions with a material imbalance are read differently from the two points of view and a pawn more or
less no longer moves a position to another expert. The king-relative weights are **int8** (eight experts in the memory
of four), and a small **pawn-king subnetwork**, cached per thread, adds its view of the pawns and the kings to every
layer stack.

<p align="center"><img src="docs/networks/consilium_plebis_architecture.svg" alt="Consilium Plebis architecture: int8 HalfKA split into eight experts chosen per side by the opponent's non-pawn material, two 1024 accumulators, a pawn-king subnetwork added to the first layer of each of the eight layer stacks" width="100%"></p>

[Architecture and measurements](docs/networks/NETWORKS.md#consilium-plebis--the-network-of-triumviratus-81) ·
[network file](https://github.com/Tors3/Triumviratus-Networks/releases/tag/consilium-plebis) ·
[recipe](https://github.com/Tors3/Triumviratus-Networks/tree/main/recipes/07_consilium-plebis).

---

## Triumviratus 8.0

<details>
<summary><b>Consilium, the 8.0 network: input buckets by material</b></summary>

**Consilium**, the 8.0 network, splits its largest layer, the king-relative HalfKA inputs, into **four input buckets
by material** (chosen by the number of pieces, on top of the usual king buckets); only one is active at a time, so the
layer has four times the weights at almost the cost of one. To our knowledge it is **the first engine with
piece-count buckets on the input layer**. The idea is the author's own, taken from the mixture-of-experts models of
language AI; in the project's notes and code each of these buckets is called an "expert".

<p align="center"><img src="docs/networks/consilium_architecture.svg" alt="Consilium architecture: four HalfKA experts by material band, two 1024 accumulators, eight layer stacks chosen by piece count" width="100%"></p>

[How it was built](docs/networks/NETWORKS.md#consilium--the-triumviratus-80-network) ·
[why it is new](docs/project/NOVELTIES.md#1-consilium-experts-by-material-on-the-first-layer)

<details>
<summary><b>Input buckets and "experts"</b></summary>

The buckets are chosen by a fixed rule, the material on the board, not by a learned gate as in the mixture-of-experts
models of language AI, where the idea came from; "expert" is the project's own name for each of them. Other routing
schemes of NNUE networks work the same way: king buckets on the input layer (chosen by king square) and output buckets
or layer stacks after the accumulator (chosen by piece count). What is new in Consilium is not the routing itself but
where material is used: on the input layer, which holds almost all the weights, rather than only in the small layers
after it.

</details>

<details>
<summary><b>What else is new in 8.0</b></summary>

[`NOVELTIES.md`](docs/project/NOVELTIES.md) compares each technique with the published work of other engines.

- **`PassedPawns`**, an input block of our own for passed pawns;
- **corrections per network expert** (`CorrPhase`) and **search margins per expert**;
- **move ordering with chess knowledge**: knight outposts, the capture of a bishop of the pair;
- **time management**: more time when the opponent does not play the expected reply (the surprise rule), less time
  when behind on the clock, rules for defending;
- a **restructured search**, re-tuned by SPSA on Consilium, with the **causal reduction** of quiet moves;
- faster code at an identical search tree, buffered UCI I/O and a high-resolution clock;
- **Chess960** support, and **one executable for every x86-64 CPU**, from SSE4.1 to AVX-512.

</details>

</details>

## Rating lists

On **CCRL Blitz** (list of 14 November 2026) the new **Triumviratus 8.1** on one CPU enters at **second place** in
the main table (3796 ± 18, 800 games), behind Stockfish 19 on 8 CPUs (3803), and is **first** among the single-CPU
engines, ahead of Stockfish 19 on one CPU (3791 ± 10). On **CCRL 40/15** (list of 13 November 2026) Triumviratus 8.0
on 4 CPUs is **second** (3647 ± 17), 3 points behind Stockfish 19 on 4 CPUs (3650), and Triumviratus 8.0 is **first**
among the single-CPU engines (3634 ± 15; Stockfish 19 on one CPU: 3629 ± 11). On **CCRL 40/2 FRC** (Chess960)
Triumviratus 8.0 is **second** (4104 ± 10), behind Stockfish 19 (4115).

**CCRL Blitz** (2 min + 1 s), list of 2026-11-14

| version | rating | rank | games |
|---|---:|---:|---:|
| **Triumviratus 8.1** (1 CPU) | **3796** ± 18 | **2**; **1** (single-CPU) | 800 |
| Triumviratus 8.0 (1 CPU) | 3784 ± 13 | | 1,682 |
| Triumviratus 7.0 (8 CPU) | 3779 ± 20 | | 1,106 |
| Triumviratus 7.0 (1 CPU) | 3755 ± 12 | | 2,015 |
| Triumviratus 6.0 (1 CPU) | 3743 ± 12 | | 2,056 |
| Triumviratus 4.2 (1 CPU) | 3666 ± 13 | | 1,518 |

**CCRL 40/15** (40 moves in 15 minutes, with increment), list of 2026-11-13

| version | rating | rank | games |
|---|---:|---:|---:|
| **Triumviratus 8.0** (4 CPU) | **3647** ± 17 | **2** | 662 |
| **Triumviratus 8.0** (1 CPU) | **3634** ± 15 | **1** (single-CPU) | 860 |
| Triumviratus 6.0 (4 CPU) | 3632 ± 16 | | 718 |
| Triumviratus 7.0 (1 CPU) | 3607 ± 13 | | 1,166 |
| Triumviratus 5.0 (4 CPU) | 3606 ± 15 | | 924 |
| Triumviratus 6.0 (1 CPU) | 3606 ± 13 | | 1,018 |
| Triumviratus 5.0 (1 CPU) | 3572 ± 16 | | 717 |

**CCRL 40/2 FRC** (Chess960, 40 moves in 2 minutes), list of 2026-11-01

| version | rating | rank | games |
|---|---:|---:|---:|
| **Triumviratus 8.0** | **4104** ± 10 | **2** | 3,047 |

<sub>The rank is the one in the main table of each list, which shows the best version of every engine (for the 1-CPU
row, the single-CPU table); ranks are tie bands shared by the engines inside the interval. The lists are not
comparable with each other.</sub>

<details>
<summary><b>Our matches and test suites for the 8.1 release</b></summary>

Our own matches of 8.1 (against 8.0 and Stockfish 19) are in the [8.1 section](#triumviratus-81) above.

| opponent | tester | games | conditions | +W =D −L | Elo (Triumviratus) |
|---|---|---:|---|---|---:|
| **ShashChess 42** | Maurizio Platino | 400 | 60+1, 1 thread, AVT2026d openings | +5 =391 −4 | **+1 ± 5** |

<sub>The 8.1 pre-release of 4 November 2026 against ShashChess 42, both with default settings and their universal
executables, 256 MB hash, each opening played with both colours; 391 draws. ± as reported by the tester's GUI
(TorsGUI).</sub>

| suite | tester | result |
|---|---|---|
| 256 difficult positions 2023 (Eduard Nemeth), 10 s | Maurizio Platino | **173 / 256** with the Position Solver of 28 October (ShashChess 42: 154, Stockfish 19: 146) |

The tables of the 8.0 release (our matches against 7.0 and Stockfish 18, IQ4, ENET 2026, the testers' matches) are
archived in [`docs/tests/`](docs/tests/README.md#80-release-the-readme-summary-archived). Games and details:
[`docs/tests/`](docs/tests/) and [Triumviratus-Testing](https://github.com/Tors3/Triumviratus-Testing).

</details>

## Download

From the [v8.1 release](https://github.com/Tors3/Triumviratus/releases/tag/v8.1):
`Triumviratus_8.1_windows_universal.exe`, one file for every x86-64 CPU with SSE4.1 and POPCNT, with the network
embedded. At start-up it picks the best of seven builds for the CPU (SSE4.1, AVX2 without PEXT, AVX2, AVX-VNNI,
AVX-512, AVX-512 VNNI, AVX-512 VBMI2). The engine name is `Triumviratus - 8.1`. The same release has **Linux** builds
(SSE4.1, AVX2 without PEXT, AVX2, AVX-512; statically linked, for any distribution) and **macOS** builds (Apple
Silicon and Intel). Builds for **Android** of 8.0 are in the [v8.0 release](https://github.com/Tors3/Triumviratus/releases/tag/v8.0).

## How to compile

On Windows one PowerShell command (not as administrator) builds Triumviratus for your CPU from the current `main`:

```powershell
Set-ExecutionPolicy -Scope Process Bypass -Force; irm https://raw.githubusercontent.com/Tors3/Triumviratus/main/build/variants_here.ps1 -OutFile $env:TEMP\variants_here.ps1; & $env:TEMP\variants_here.ps1 -Day (Get-Date -Format yyyyMMdd) -Variants @()
```

It installs git if it is missing, checks Visual Studio 2022 with its clang components (if they are missing it
downloads [`build/setup_toolchain.ps1`](build/setup_toolchain.ps1) and says how to run it), downloads the source and
the network (checked by SHA-256 and MD5), and builds with PGO every variant your CPU can run, each one verified by
`bench`. The executables are in `%USERPROFILE%\Triumviratus_release\variants\`, and a zip of the same folder is left on
the Desktop. `-Variants` with one or more names builds only those, and `-Ref <branch, tag or commit>` builds another
version: `-Ref dev` builds the 9.0 development engine with Lex Hortensia. The seven variants:

- `sse41`: x86-64 CPUs without AVX2;
- `avx2-nopext`: AVX2 where PEXT is slow (AMD Zen 1 and Zen 2);
- `avx2`: AVX2 with fast PEXT (Intel Haswell and later, AMD Zen 3 and later);
- `avxvnni`: AVX-VNNI without AVX-512 (Intel Core of the 12th generation and later, Core Ultra);
- `avx512`: AVX-512 without VNNI (Intel Skylake-SP and Skylake-X);
- `vnni512`: AVX-512 with VNNI (Intel Cascade Lake and later, AMD Zen 4 and later);
- `avx512icl`: AVX-512 with VBMI2 (Intel Ice Lake and later, AMD Zen 4 and later).

**Building from source.** On Windows, [`build/release.ps1`](build/release.ps1) downloads the source and the network
(checked by SHA-256 and MD5), checks the compiler and builds with PGO. Each variant's profile is recorded on a CPU
that runs it: every machine builds and verifies the variants its CPU runs, then one machine joins the profiles into the
universal executable, which the others verify by bench (instructions at the top of the script; from 8.1 on).
`source/universal/build_universal.ps1` builds everything on one machine in one go. `make -C source` builds the engine
of the branch with its network (Consilium Plebis on `main`, Lex Hortensia on `dev`), embedded when
the `.nnue` file is in `source/`, otherwise read from beside the binary. macOS and Linux builds come from the GitHub Actions
workflows [`macos.yml`](.github/workflows/macos.yml) and [`linux.yml`](.github/workflows/linux.yml).

**Large pages (recommended).** The network is large (about 250 MB of weights in 8.1, 205 MB in 9.0), and every evaluation reads rows
scattered over the whole block, so on the normal 4 KB pages the processor loses time translating addresses. On 2 MB
pages Triumviratus is about 7% faster at the same search tree (Xeon, 8.1 development build, 29 October 2026). On
Windows they need the "Lock pages in memory" right: run `secpol.msc`, open *Local Policies > User Rights Assignment >
Lock pages in memory*, add your user, then sign out and back in. The engine reports the outcome at start-up:
`info string Hash: ... MB, large pages ON` for the hash table and `info string NNUE weights: shared (created, large
pages, ...)` for the network. On Linux it asks for transparent huge pages (`madvise`), which most distributions grant
by default. The UCI option `LargePages` (default 1) turns them off.

<details>
<summary><b>Position Solver, for the analysis of hard positions</b></summary>

[Triumviratus 8.1 Position Solver](https://github.com/Tors3/Triumviratus/releases/tag/v8.1-possolver) is the same
engine with search settings chosen for test positions (analysis mode always on, a two-line search that pauses in quiet
positions, a preference for the most direct win). It is made for solving and analysing positions, not for games: for
games, use 8.1. On Eduard Nemeth's "256 difficult positions 2023" at 10 s per position, Maurizio Platino measured 173
solved with the Position Solver of 28 October, against 154 for ShashChess 42 and 146 for Stockfish 19. The
[8.0 Position Solver](https://github.com/Tors3/Triumviratus/releases/tag/v8.0-possolver) solved 153 of 183 on IQ4 and
157 of 200 on Arasan 2026 at 1 s per position, against 145 and 137 for 8.0 (details in
[DEVELOPMENT_8.0.md §49](docs/development/archive/DEVELOPMENT_8.0.md)).

</details>

## Credits

**Maurizio Platino** is the project's tester and search-tuner. Beyond SPSA tuning, he tests the engine on hard
positions at long time controls and against other engines on his own machine, and shares with the author the cost of
the cloud GPUs on which the networks are trained. Maurizio has been a fundamental asset for this project: without
Maurizio, the fast development that started with version 4 would never have been possible.

**Mark Tang** is an important tester and collaborator of the project, for his testing and reports during development.
He tested almost every 8.0 pre-release extensively, in matches and on tactical test suites such as IQ4, and his reports shaped the release. His remark that
Stoofvlees answers very quickly between two moves started the line of thought that led to the surprise rule of 8.0's
time management. Many thanks to him.

<details>
<summary><b>Other contributors and testers</b></summary>

**A Tin Man** sent the project's first external code contribution: speed at an identical search tree, with a legal
move generator ported from his own engine, [Zoomies](https://github.com/CodeAdopter/Zoomies), and an AVX-VNNI variant
of the universal executable (+6% to +9% on the Intel Raptor Lake processors measured), merged for 8.1.

**Bastiii** reviewed the code of the 8.1 development and found a race between threads in the transposition table, dead
work in the evaluation and a static exchange evaluation that ignored the gain of a promotion; the fixes are in 8.1.

**Houze Guo** sent speedups of the evaluation for processors without AVX-512: the pawn cache in the AVX2 refresh of the
accumulators, the sums of the first layer kept in registers, and the two perspectives updated one after the other.
Measured on four processors (Skylake-SP, Zen 4, Raptor Lake-U, and Raptor Cove by A Tin Man), they save 1.7% to 3.2% of
the instructions per node in the AVX2 and AVX-VNNI builds; merged for 8.1. A second contribution keeps the last layers
of the network in registers in the AVX-512 builds and skips empty work in the refresh: -0.2% cycles per node on
Skylake-SP and -2.3% in the AVX-512 VNNI build on Zen 4, at an identical search tree; merged for 8.1.

Details of both contributions: [Contributions](docs/project/CONTRIBUTING.md#contributions).

**Andres (EveAnn)** ran a 1,500-game gauntlet of the 11 October 8.0 pre-release against fifteen engines.

**Prometheus96** generated the logo, which was then reworked and converted to SVG.

</details>

<details>
<summary><b>Code from other projects</b></summary>

- **[BBC](https://github.com/maksimKorzh/bbc)** (Bit Board Chess) by **Maksim Korzh** (GPLv3): the engine started from
  BBC in 2024. The board representation, the attack tables and magic numbers, the move encoding and generator, the
  random keys, FEN parsing, perft and parts of the UCI input still descend from it, rewritten and extended over the
  years; each of these files carries a note of its origin. The input polling came to BBC from VICE by Richard Allbert.
  Many thanks to Maksim Korzh for publishing BBC.
- **[Fathom](https://github.com/jdart1/Fathom)** (MIT): Syzygy tablebase probing.
- **[Zoomies](https://github.com/CodeAdopter/Zoomies)** by A Tin Man (MIT, © 2026 Angelo Wolff) and
  **[Surge](https://github.com/nkarve/surge)** (MIT, © 2020 DiehardTheTryhard), from which the Zoomies generator
  descends: the legal move generator in `source/movegen_legal.h`.

</details>

<details>
<summary><b>Open-source engines studied</b></summary>

Ideas for search, move ordering, time management, pruning and network inputs were studied from these engines and,
where adopted, implemented in our own way and re-tuned on the project's own network:

- **[Stockfish](https://github.com/official-stockfish/Stockfish)** (GPLv3): studied for the search. Up to 8.0 the
  engine contained Stockfish code: the NNUE inference ported from SFNNv16 and a search written in October 2026 on the
  algorithmic base of Stockfish 19 (tag `v8.0`). In 8.1 the inference is Consilium Plebis's own and the search was
  rewritten in the project's own code and order.
- **[Pawnocchio](https://github.com/JonathanHallstrom/pawnocchio)**: the **`PawnPair`** input block (pairs of pawns on
  the same or adjacent files), **invented by Jonathan Hallström** and also used by Stormphrax and Viridithas; our
  implementation and weights are our own, the idea is his.
- **[Reckless](https://github.com/codedeliveryservice/Reckless)**: quiet move-ordering terms, TT prefetch, capture ordering.
- **[Caissa](https://github.com/Witek902/Caissa)**: node-count move cache, quiescence capture history, moves-left time curve.
- **[Alexandria](https://github.com/PGG106/Alexandria)**: the multiplicative time-management factors.
- **[Berserk](https://github.com/jhonnold/berserk)**, **[Obsidian](https://github.com/gab8192/Obsidian)**,
  **[Ethereal](https://github.com/AndyGrant/Ethereal)**, **[Stormphrax](https://github.com/Ciekce/Stormphrax)**,
  **[Viridithas](https://github.com/cosmobobak/viridithas)**: search, pruning and ordering refinements.
- **[PlentyChess](https://github.com/Yoshie2000/PlentyChess)**: internal iterative reduction with a shallow hash
  entry, the aspiration fail-high rule, and the handling of captures the ProbCut has refuted.
- **[Integral](https://github.com/aronpetko/integral)**: corrections that learn toward the draw near a repetition.
- **Coda**: the draw by insufficient material after a capture, and the hash-cut refinements.
- **[ShashChess](https://github.com/amchess/ShashChess)** by Andrea Manzo: the root classification by style behind
  the `AnGold` analysis mode of the Pos Solver.
- **Crystal** by Joseph Ellis: the analysis ideas behind `AnCrystal`, `AnKingDanger` and the other Pos Solver components
  that remove the blind spots of aggressive pruning.

The **`PassedPawns`** input block (one input per passed pawn) is an original feature of this project.

</details>

The open-source computer-chess community is what makes a project like this possible.

## Contributing

`main` holds the development after 8.1, merged from the working branch [`dev`](https://github.com/Tors3/Triumviratus/tree/dev);
released versions are on the [Releases](https://github.com/Tors3/Triumviratus/releases) page. How to send code or test
results: [CONTRIBUTING.md](docs/project/CONTRIBUTING.md).

## Earlier releases

<details>
<summary>7.0, 6.0 and older versions</summary>

- **7.0** (tag `v7.0`): the network `legio-septima`, the first trained from scratch with all its blocks, including
  `PassedPawns`; +21.3 ± 6.7 over 6.0 at 25+0.25. [`DEVELOPMENT_7.0.md`](docs/development/archive/DEVELOPMENT_7.0.md)
- **6.0**: the `TRANN1` architecture, the `nn-rubicon-alea-v3` network and TMv2 time management; +53.0 ± 12.3 over
  5.1 at 40+0.4. [`DEVELOPMENT_6.0.md`](docs/development/archive/DEVELOPMENT_6.0.md)
- Older versions: [`HISTORY.md`](docs/project/HISTORY.md).

</details>

## License

[![License: GPLv3](https://img.shields.io/badge/license-GPLv3-blue.svg)](COPYING)

<details>
<summary>GPLv3: what is the project's own and where the rest comes from</summary>

> **GPLv3**, see [`COPYING`](COPYING). The engine descends from BBC by Maksim Korzh (GPLv3), and up to 8.0 it also
> contained code from Stockfish (GPLv3); the whole project is distributed under GPLv3, and the files with derived code
> carry a note of their origin. The files of the Consilium inference (`source/consilium/`, `source/consilium_bridge.*`)
> add a term allowed by section 7(b) of the GPLv3: whoever copies or adapts them must keep the attribution to
> Triumviratus in the files and in the credits of the program that contains them.
>
> **What is the project's own:**
> - **the networks**: Consilium, with four input buckets chosen by material (architecture TRANN3), trained by the
>   project from random initialisation, and Consilium Plebis (TRANN4, eight input buckets per side), with no Stockfish
>   network as seed or teacher
>   ([`NETWORKS.md`](docs/networks/NETWORKS.md)), and the inference code that runs them, written from a specification;
> - **the `PassedPawns` input block**, an original feature;
> - **the search code of 8.1**, including the code that passes each move to the network (incremental updates of the
>   accumulators and their caches), the transposition table and the move picker;
> - **the rules added to time management**: the surprise rule, less time when behind on the clock, the defence rules;
> - **the techniques listed as new** in [`NOVELTIES.md`](docs/project/NOVELTIES.md);
> - **the measurement method**: every search change by SPRT, every speed change by hardware counters at an identical
>   search tree, with the numbers published.
>
> **Where the rest comes from.** The board, the attack tables and the basic infrastructure descend from **BBC**;
> Syzygy probing is **Fathom** and the legal move generator comes from **Zoomies** and **Surge** (MIT). Up to 8.0 the
> NNUE inference was ported from Stockfish's SFNNv16 and the search was written on the algorithmic base of Stockfish
> 19's search. In 8.1 the inference was written again from a specification of our own and every block of the search
> was rewritten in the project's own code and order, using the techniques common to the engines of today. The
> `PawnPair` input block implements a feature designed by Jonathan Hallström for
> Pawnocchio; the implementation and the weights are ours.

</details>

---

<div align="center">

**Enjoyed a game with Triumviratus?** Buy its next network a coffee ☕ Every contribution, even 1 €, becomes
training time.

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/triumviratus)

</div>

---

<sub>Developed openly and with significant AI assistance.</sub>
