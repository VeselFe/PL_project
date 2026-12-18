#include "game_internal.h"
#include <stdlib.h>
#include <string.h>

Game *game_create(void)
{
    Game *game = calloc(1, sizeof *game);
    if (!game) return NULL;

    game->player = WHITE;
    game->forced = -1;
    for (int i = 0; i < CELLS; ++i) {
        int row = i / SIDE;
        int col = i % SIDE;
        if ((row + col) % 2 != 0) continue;
        if (row < 2) game->board[i] = WHITE;
        if (row >= SIDE - 2) game->board[i] = BLACK;
    }
    return game;
}

void game_free(Game *game)
{
    free(game);
}

int game_board(const Game *game, int *out, int capacity)
{
    if (!game || !out || capacity < CELLS) return GAME_ERROR;
    memcpy(out, game->board, sizeof game->board);
    return GAME_OK;
}

int game_player(const Game *game)
{
    return game ? game->player : GAME_ERROR;
}

int game_forced(const Game *game)
{
    return game ? game->forced : GAME_ERROR;
}

static int collect(const Game *game, int capture, Move *moves)
{
    int count = 0;
    int distance = capture ? 2 : 1;
    for (int from = 0; from < CELLS; ++from) {
        if (game->forced != -1 && from != game->forced) continue;
        int piece = game->board[from] * game->player;
        if (piece <= 0) continue;

        for (int dy = -1; dy <= 1; dy += 2) {
            if (!capture && piece != KING && dy != game->player) continue;
            for (int dx = -1; dx <= 1; dx += 2) {
                int row = from / SIDE + distance * dy;
                int col = from % SIDE + distance * dx;
                if (row < 0 || row >= SIDE || col < 0 || col >= SIDE) continue;
                int to = row * SIDE + col;
                if (game->board[to] != EMPTY) continue;
                if (capture && game->board[(from + to) / 2] * game->player >= 0)
                    continue;
                moves[count++] = (Move){from, to};
            }
        }
    }
    return count;
}

/* Проверяем отсутствие ходов до ничьей, даже на 80-м ходу. */
static int evaluate(const Game *game, Move *moves, int *count)
{
    *count = collect(game, 1, moves);
    if (!*count && game->forced == -1)
        *count = collect(game, 0, moves);
    if (!*count) return -game->player;
    if (game->quiet_turns >= 80) return DRAW;
    return PLAYING;
}

int game_result(const Game *game)
{
    Move moves[MAX_MOVES];
    int count;
    if (!game) return GAME_ERROR;
    return evaluate(game, moves, &count);
}

int game_moves(const Game *game, Move *out, int capacity)
{
    Move moves[MAX_MOVES];
    int count;
    if (!game || !out || capacity < 0) return GAME_ERROR;
    if (evaluate(game, moves, &count) != PLAYING) return 0;
    if (capacity < count) return GAME_ERROR;
    memcpy(out, moves, count * sizeof *moves);
    return count;
}

int game_apply(Game *game, int from, int to)
{
    Move moves[MAX_MOVES];
    int count = game_moves(game, moves, MAX_MOVES);
    int i = 0;
    while (i < count && (moves[i].from != from || moves[i].to != to)) ++i;
    if (i >= count) return GAME_ERROR;

    int piece = game->board[from];
    int capture = abs(to / SIDE - from / SIDE) == 2;
    int last_row = game->player == WHITE ? SIDE - 1 : 0;
    int promote = abs(piece) == 1 && to / SIDE == last_row;
    game->board[from] = EMPTY;
    game->board[to] = promote ? piece * KING : piece;
    if (capture) game->board[(from + to) / 2] = EMPTY;

    if (capture || promote) game->quiet_turns = 0;
    else ++game->quiet_turns;

    if (capture && !promote) {
        game->forced = to;
        if (collect(game, 1, moves)) return GAME_OK;
    }
    game->forced = -1;
    game->player = -game->player;
    return GAME_OK;
}
