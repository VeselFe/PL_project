#ifndef DATA_LAYER_H
#define DATA_LAYER_H

#ifndef CONSTANTS_H
#include "constants.h"
#endif

typedef struct
{
    int x;
    int y;
} Coord;

typedef struct 
{
    Coord from;
    Coord to;
} Move;

typedef struct 
{
    int board[BOARD_SIZE][BOARD_SIZE];
    int player;
    Coord forced;
    int quiet_turns;
} GameState;

int data_layer_get_player( const GameState* state );
int data_layer_get_cell( const GameState* state, int x, int y );
int data_layer_get_quiet_turns( const GameState* state );
int data_layer_get_forced( const GameState* state, Coord* out );

int data_layer_request_move( const GameState* state, Move* out_move );

#endif