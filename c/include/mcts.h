#ifndef MCTS_H
#define MCTS_H

#include "game_rules.h"

int mcts_search( const GameState *state, int iterations, Move *out_move );

#include "experience.h"

int mcts_search_with_model( const GameState *state, int iterations, Move *out_move, const Experience *model );
void mcts_seed( unsigned seed );

#endif