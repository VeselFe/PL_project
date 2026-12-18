#include "../src/game_internal.h"
#include "experience.h"
#include "mcts.h"
#include <assert.h>
#include <stdio.h>

static void initial_position(void)
{
    Game *g = game_create();
    assert(g && game_player(g) == WHITE && game_forced(g) == -1);
    int board[CELLS];
    assert(game_board(g, board, CELLS) == GAME_OK);
    for (int i = 0; i < CELLS; ++i) {
        int dark = (i / SIDE + i % SIDE) % 2 == 0;
        int expected = i < 12 ? WHITE : i >= 24 ? BLACK : EMPTY;
        assert(board[i] == (dark ? expected : EMPTY));
    }
    Move moves[MAX_MOVES];
    assert(game_moves(g, moves, MAX_MOVES) == 5);
    assert(game_moves(g, moves, 4) == GAME_ERROR);
    assert(game_apply(g, -1, CELLS) == GAME_ERROR);
    assert(game_apply(g, 7, 12) == GAME_OK); /* b2 a3 */
    assert(g->board[7] == EMPTY && g->board[12] == WHITE);
    assert(game_player(g) == BLACK && g->quiet_turns == 1);
    assert(mcts_choose(g, 10, moves) == NOT_IMPLEMENTED);
    assert(experience_save(NULL, NULL) == NOT_IMPLEMENTED);
    assert(experience_load(NULL, NULL) == NOT_IMPLEMENTED);
    game_free(g);
}

static void capture_chain(void)
{
    Game g = {.player = WHITE, .forced = -1, .quiet_turns = 79};
    g.board[0] = g.board[11] = WHITE;  /* a1, f2 */
    g.board[7] = g.board[19] = g.board[16] = BLACK; /* b2, b4, e3 */
    assert(game_apply(&g, 11, 4) == GAME_ERROR);
    assert(game_apply(&g, 0, 14) == GAME_OK); /* a1 c3 */
    assert(g.board[7] == EMPTY && g.quiet_turns == 0);
    assert(game_player(&g) == WHITE && game_forced(&g) == 14);
    Move moves[MAX_MOVES];
    assert(game_moves(&g, moves, MAX_MOVES) == 1);
    assert(moves[0].from == 14 && moves[0].to == 24);
    assert(game_apply(&g, 11, 21) == GAME_ERROR);
    assert(game_apply(&g, 14, 24) == GAME_OK); /* c3 a5 */
    assert(game_player(&g) == BLACK && game_forced(&g) == -1);
}

static void backward_capture(void)
{
    Game g = {.player = WHITE, .forced = -1};
    g.board[14] = WHITE;
    g.board[7] = BLACK;
    assert(game_apply(&g, 14, 19) == GAME_ERROR); /* Взятие обязательно. */
    assert(game_apply(&g, 14, 0) == GAME_OK);
    assert(game_result(&g) == WHITE);
    assert(game_apply(&g, 0, 7) == GAME_ERROR);
}

static void promotion(void)
{
    Game g = {.player = WHITE, .forced = -1};
    g.board[19] = WHITE;
    g.board[26] = g.board[28] = BLACK;
    assert(game_apply(&g, 19, 33) == GAME_OK); /* b4 d6, далее есть e5 */
    assert(g.board[33] == WHITE * KING && game_player(&g) == BLACK);
    assert(game_forced(&g) == -1);

    Game h = {.player = BLACK, .forced = -1, .quiet_turns = 79};
    h.board[7] = BLACK;
    h.board[23] = WHITE;
    assert(game_apply(&h, 7, 0) == GAME_OK);
    assert(h.board[0] == BLACK * KING && h.quiet_turns == 0);
    assert(game_apply(&h, 23, 28) == GAME_OK);
    assert(game_apply(&h, 0, 7) == GAME_OK); /* Дамка идёт назад. */
}

static void endings(void)
{
    Game g = {.player = WHITE, .forced = -1};
    g.board[0] = WHITE;
    g.board[35] = BLACK * KING;
    g.board[7] = g.board[14] = BLACK;
    assert(game_result(&g) == BLACK); /* a1 заблокирована */

    Game h = {.player = WHITE, .forced = -1};
    h.board[0] = WHITE * KING;
    h.board[35] = BLACK * KING;
    for (int i = 0; i < 20; ++i) {
        assert(game_apply(&h, 0, 7) == GAME_OK);
        assert(game_apply(&h, 35, 28) == GAME_OK);
        assert(game_apply(&h, 7, 0) == GAME_OK);
        assert(game_result(&h) == PLAYING);
        assert(game_apply(&h, 28, 35) == GAME_OK);
    }
    assert(game_result(&h) == DRAW);
    Move moves[MAX_MOVES];
    assert(game_moves(&h, moves, MAX_MOVES) == 0);
    assert(game_apply(&h, 0, 7) == GAME_ERROR);
}

int main(void)
{
    initial_position();
    capture_chain();
    backward_capture();
    promotion();
    endings();
    puts("C tests passed");
    return 0;
}
