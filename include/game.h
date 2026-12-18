#ifndef GAME_H
#define GAME_H

enum { SIDE = 6, CELLS = SIDE * SIDE, MAX_MOVES = 6 * 4 };
enum { EMPTY = 0, WHITE = 1, BLACK = -1, KING = 2 };
enum { PLAYING = 0, DRAW = 2 }; /* Победитель обозначается WHITE или BLACK. */
enum { GAME_OK = 0, GAME_ERROR = -2, NOT_IMPLEMENTED = -3 };

typedef struct Game Game;
typedef struct { int from, to; } Move;

/* Владелец указателя вызывает game_free один раз. NULL при нехватке памяти. */
Game *game_create(void);
void game_free(Game *game);

/* Нумерация a1=0, b1=1, ..., f6=35. Фигура = цвет * (1 или KING).
   Все функции ниже возвращают GAME_ERROR при ошибке аргументов. */
int game_board(const Game *game, int *out, int capacity);
int game_player(const Game *game);
int game_forced(const Game *game); /* -1 или индекс шашки для продолжения */
int game_result(const Game *game);
/* Число записанных ходов. Буфер на MAX_MOVES элементов всегда достаточен. */
int game_moves(const Game *game, Move *out, int capacity);
/* Один шаг или прыжок. При ошибке состояние сохраняется. */
int game_apply(Game *game, int from, int to);

#endif
