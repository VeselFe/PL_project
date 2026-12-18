#ifndef DATA_LAYER_H
#define DATA_LAYER_H

typedef struct {
    int board[36];
    int player;
    int forced;
    int quiet_turns;
} GameState;

int data_layer_get_player( const GameState *state );

#endif