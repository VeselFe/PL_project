#ifndef MCTS_H
#define MCTS_H

#include "experience.h"
#include "game_rules.h"

int mcts_search( const GameState *state, int iterations, const Experience *model, Move *out_move );

#endif