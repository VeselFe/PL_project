#ifndef GAME_RULES_H
#define GAME_RULES_H

#include "data_layer.h"

enum
 {
    GAME_EMPTY = 0,
    GAME_WHITE = 1,
    GAME_BLACK = -1,
    GAME_WHITE_KING = 2,
    GAME_BLACK_KING = -2,
    GAME_DRAW_LIMIT = 80,
    /* Верхняя граница даже для учебных позиций с лишними фигурами. */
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

/* Не изменяет state. Записывает число ходов в *move_count (обязателен).
   Каждый ход — один шаг или прыжок. В конце партии ходов нет.
   moves принадлежит вызывающему коду, capacity >= 0 задана в элементах Move.
   NULL допустим только при capacity == 0: запрос числа ходов, GAME_OK.
   При нехватке места возвращает GAME_INSUFFICIENT_CAPACITY, сообщает
   полное число ходов и оставляет массив нетронутым. Иначе GAME_OK. */
int game_get_legal_moves( const GameState* state, Move* moves, int capacity, int* move_count );

/* GAME_OK: изменяет только *state. При продолжении серии сохраняет игрока.
   GAME_ILLEGAL_MOVE: ход в пределах доски запрещён правилами.
   При любой ошибке состояние не меняется. */
int game_apply_move( GameState* state, Move move );

/* Не изменяет state. При GAME_OK записывает код GameResult в *result.
   result обязателен. Отсутствие ходов имеет приоритет перед ничьей. */
int game_get_result( const GameState* state, int* result );

#endif
