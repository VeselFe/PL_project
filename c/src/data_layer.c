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
    if( state == NULL || out_move == NULL ) 
    {
        return DATA_LAYER_ERROR;
    }

    // тестовый чек отправки хода
    out_move->from = (Coord){0, 1};
    out_move->to = (Coord){1, 2};

    return 0;
}