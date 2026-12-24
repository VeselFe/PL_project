#ifndef EXPERIENCE_H
#define EXPERIENCE_H

#include "game_rules.h"
#include "constants.h"

typedef enum
{
    FEATURE_PIECES,
    FEATURE_KINGS,
    FEATURE_ADVANCEMENT,
    FEATURE_CENTER,
    FEATURE_TURN,
    FEATURE_MOBILITY,
    FEATURE_CAPTURES,
    FEATURE_THREATS,
    FEATURE_PROMOTION,

    FEATURE_PROTECTED,
    FEATURE_ISOLATED,
    FEATURE_BACK_ROW,
    FEATURE_EDGE,
    FEATURE_BLOCKED,
    FEATURE_KING_CENTER,
    FEATURE_PROMOTION_DISTANCE,

    FEATURE_COUNT
} Feature;

typedef struct 
{ 
    double weights[FEATURE_COUNT]; 
    uint64_t games_played;
    
} Experience;

int experience_save( const Experience *model, const char *filename );
int experience_load( Experience *model, const char *filename );

double experience_value( const Experience *model, const GameState *state );
int experience_learn( Experience *model, const GameState *history, int count, GameResult result );

#endif