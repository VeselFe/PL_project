#ifndef GAME_RULES_H
#define GAME_RULES_H

#include "constants.h"

enum
 {
    GAME_EMPTY = 0,
    GAME_WHITE = 1,
    GAME_BLACK = -1,
    GAME_WHITE_KING = 2,
    GAME_BLACK_KING = -2,
    GAME_DRAW_LIMIT = 80,
    GAME_MAX_MOVES = 4 * CELL_COUNT
};

typedef enum 
{
    GAME_OK = 0,
    GAME_INVALID_ARGUMENT = -10,
    GAME_INSUFFICIENT_CAPACITY = -11,
    GAME_ILLEGAL_MOVE = -12
} GameStatus;

typedef enum 
{
    GAME_ONGOING = 10,
    GAME_WHITE_WIN,
    GAME_BLACK_WIN,
    GAME_DRAW
} GameResult;

typedef struct
{
    int x;
    int y;
} Coord;

typedef struct 
{
    Coord from;
    Coord to;
} Move;

typedef struct 
{
    int board[BOARD_SIZE][BOARD_SIZE];
    int player;
    Coord forced;
    int quiet_turns;
} GameState;


int game_get_legal_moves( const GameState* state, Move* moves, int capacity, int* move_count );
int game_apply_move( GameState* state, Move move );
int game_get_result( const GameState* state, int* result );

#endif
