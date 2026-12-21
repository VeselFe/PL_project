#ifndef DATA_LAYER_H
#define DATA_LAYER_H

#include <stdint.h>

#include "constants.h"
#include "game_rules.h"


int data_layer_get_player( const GameState* state );
int data_layer_get_cell( const GameState* state, int x, int y );
int data_layer_get_quiet_turns( const GameState* state );
int data_layer_get_forced( const GameState* state, Coord* out );

int data_layer_request_move( const GameState* state, Move* out_move );
int data_layer_request_move_ex( const GameState *state,
                                int iterations,
                                int use_experience,
                                Move *out_move );
long data_layer_games_played( void );

int data_layer_learn( const GameState *history, int count, GameResult result );
int data_layer_save( const char *filename );
int data_layer_load( const char *filename );
void data_layer_reset( void );

void data_layer_set_seed( unsigned int seed );

#endif