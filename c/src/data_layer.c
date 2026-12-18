#include <stddef.h>

#include "data_layer.h"
#include "constants.h"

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
    if( state == NULL || x < 0 || x >= CELL_COUNT || y < 0 || y >= CELL_COUNT ) 
    {
        return DATA_LAYER_ERROR;
    }

    return state->board[y][x];
}

Coord data_layer_get_forced( const GameState *state )
{
    if( state == NULL ) 
    {
        return DATA_LAYER_ERROR;
    }

    return state->forced;
}

int data_layer_get_quiet_turns( const GameState *state )
{
    if( state == NULL ) 
    {
        return DATA_LAYER_ERROR;
    }

    return state->quiet_turns;
}