#include <stddef.h>

#include "data_layer.h"

int data_layer_get_player(const GameState *state)
{
    if( state == NULL )   
    {
        return 0;
    }

    return state->player;
}