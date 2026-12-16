#pragma once
#ifndef SEE_H
#define SEE_H

#include "defs.h"
#include "threads.h"

// Piece values for SEE
// 04/10/2026: values in the units of the search margins (pawn 208), the same as unit_value in
// search/09_history.inc. Before 100/320/330/500/900.
// 21/10/2026 (agent SEE): constexpr, so that the release can check the parameters SeeVal* against it (01_params.inc).
static constexpr int see_piece_values[12] = {
    208, 781, 825, 1276, 2538, 20000,  // P N B R Q K
    208, 781, 825, 1276, 2538, 20000   // p n b r q k
};

// Piece values: SeeValP..SeeValQ (search/01_params.inc), one table for every position. The release reads the constant
// tables (here and in see.cpp, static_assert in 01_params.inc); the development builds read the copies g_see_val16
// and g_mat_val16, synced at setoption. From 28/10 to 14/12/2026 every value also had an offset per type and per
// network expert (C2Val, then ExpVal), in tables of the thread rebuilt when the expert pair changed; on Lex Hortensia
// three self-play tests of reasoned offsets were neutral, and the offsets, their options and the tables were removed.
#ifndef TRIUMV_RELEASE
extern int g_see_val16[16];        // SeeValP..SeeValQ for both colours, kings 20000, codes 12..15 = 0
extern int g_mat_val16[16];        // the same as material values: kings 0
#endif
// Material value of every piece code (kings and codes 12..15, i.e. "no piece" & 15, are 0). The thread argument is
// unused since the per-expert tables went (14/12/2026); the callers keep it.
const int* piece_values_mat(const ThreadData& td);

extern U64 pawn_attacks[2][64];

// Static Exchange Evaluation for thread-local state
int td_see(ThreadData& td, int move);

// F-008: THRESHOLD SEE with early exit (SF see_ge style). Returns 1 if
// td_see(move) >= threshold, 0 otherwise - without simulating the full exchange.
// (25/11/2026, speed, same answers) The two bounds of the resolved list, which decide most calls before any attacker is
// looked up (see_ge_impl, see.cpp), are tested here inline with the same values; only an undecided exchange calls the
// whole test (td_see_ge_walk), which starts again from the same bounds. Before, every call (~0.9 per node) paid the
// out-of-line function with eight saved registers.
int td_see_ge_walk(ThreadData& td, int move, int threshold);
// The values the exchange evaluation reads (kings 20000).
#ifdef TRIUMV_RELEASE
alignas(64) static constexpr int see_val16_const[16] = {see_piece_values[0], see_piece_values[1], see_piece_values[2],
    see_piece_values[3], see_piece_values[4], see_piece_values[5], see_piece_values[6], see_piece_values[7],
    see_piece_values[8], see_piece_values[9], see_piece_values[10], see_piece_values[11], 0, 0, 0, 0};
static inline const int* see_values_of(const ThreadData&) { return see_val16_const; }
#else
static inline const int* see_values_of(const ThreadData&) { return g_see_val16; }
#endif
static inline int td_see_ge(ThreadData& td, int move, int threshold) {
    const int to = get_move_target(move);
    int piece = get_move_piece(move);
    const int* const val = see_values_of(td);
    int captured = td.piece_on[to];
    if (get_move_enpassant(move))
        captured = (td.side == white) ? p : P;
    int promo_gain = 0;
    if (get_move_promoted(move)) {
        const int promoted = get_move_promoted(move);
        promo_gain = val[promoted] - val[piece];
        piece = promoted;
    }
    const int gain0 = ((captured != -1) ? val[captured] : 0) + promo_gain;
    if (gain0 < threshold)
        return 0;
    if (gain0 - val[piece] >= threshold)
        return 1;
    return td_see_ge_walk(td, move, threshold);
}

#endif
