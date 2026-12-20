#ifndef EXPERIENCE_H
#define EXPERIENCE_H

#include "game_rules.h"

enum { FEATURE_COUNT = 4 };

typedef struct
{
    double weights[FEATURE_COUNT];
} Experience;

double experience_value( const Experience *model, const GameState *state );
int experience_learn( Experience *model, const GameState *history, int count, int result );

#endif
