#ifndef MCTS_H
#define MCTS_H

#include "game_rules.h"

int mcts_search( const GameState *state, int iterations, Move *out_move );

#endif