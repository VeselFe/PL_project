#ifndef GAME_INTERNAL_H
#define GAME_INTERNAL_H
#include "game.h"

/* Тесты используют это описание для подготовки отдельных позиций. */
struct Game {
    int board[CELLS];
    int player;
    int forced;
    int quiet_turns;
};
#endif
