#ifndef MCTS_H
#define MCTS_H
#include "game.h"

/* Будущий поиск UCT с бюджетом симуляций. Пока out не изменяется. */
int mcts_choose(const Game *game, unsigned simulations, Move *out);
#endif
