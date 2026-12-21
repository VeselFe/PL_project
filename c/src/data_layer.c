#include "data_layer.h"

#include <stddef.h>
#include <stdlib.h>

#include "constants.h"
#include "mcts.h"
#include "experience.h"


static Experience model = {0};


int data_layer_get_player( const GameState *state )
{
    if( state == NULL ) 
    {
        return DATA_LAYER_ERROR;
    }

    return state->player;
}

int data_layer_get_cell( const GameState *state, int x, int y )
{
    if( x < 0 || x >= BOARD_SIZE || y < 0 || y >= BOARD_SIZE ) 
    {
        return INDEX_OVERFLOW;
    }

    return state->board[y][x];
}

int data_layer_get_forced( const GameState *state, Coord *out )
{
    if( state == NULL || out == NULL ) 
    {
        return DATA_LAYER_ERROR;
    }

    *out = state->forced;
    return 0;
}

int data_layer_get_quiet_turns( const GameState *state )
{
    if( state == NULL ) 
    {
        return DATA_LAYER_ERROR;
    }

    return state->quiet_turns;
}


int data_layer_request_move( const GameState* state, Move* out_move )
{
    return data_layer_request_move_ex( state, 1000, 1, out_move );
}

int data_layer_request_move_ex( const GameState *state,
                                int iterations,
                                int use_experience,
                                Move *out_move )
{
    const Experience *current_model = NULL;

    if( state == NULL || out_move == NULL || iterations <= 0 )
    {
        return GAME_INVALID_ARGUMENT;
    }
    if( use_experience )
    {
        current_model = &model;
    }

    return mcts_search( state, iterations, current_model, out_move );
}

int data_layer_learn( const GameState *history, int count, GameResult result )
{
    return experience_learn( &model, history, count, result );
}

int data_layer_save( const char *filename )
{
    return experience_save( &model, filename );
}

int data_layer_load( const char *filename )
{
    return experience_load( &model, filename );
}

void data_layer_reset( void )
{
    model = (Experience){0};
}

long data_layer_games_played( void )
{
    return model.games_played;
}

void data_layer_set_seed( unsigned int seed )
{
    srand( seed );
}