// gcc -std=c11 -Ic/include tests/test_features.c c/src/{experience,game_rules}.c -lm -o /tmp/features_test
#include "experience.h"
#include <assert.h>

static double value( const GameState *state, Feature feature )
{
    Experience model = {0};
    model.weights[feature] = 1.0;
    return experience_value( &model, state );
}

int main( void )
{
    GameState state = { .player = GAME_WHITE, .forced = {-1, -1} };
    state.board[3][3] = GAME_WHITE;
    state.board[4][4] = GAME_BLACK;
    assert( value( &state, FEATURE_TURN ) > 0.5 );
    assert( value( &state, FEATURE_CAPTURES ) > 0.5 );
    assert( value( &state, FEATURE_THREATS ) < 0.5 );
    assert( value( &state, FEATURE_PROMOTION ) > 0.5 );
    state.player = GAME_BLACK;
    assert( value( &state, FEATURE_TURN ) < 0.5 );
    assert( value( &state, FEATURE_CAPTURES ) < 0.5 );
    assert( value( &state, FEATURE_THREATS ) > 0.5 );

    GameState king = { .player = GAME_WHITE, .forced = {-1, -1} };
    king.board[0][0] = GAME_WHITE_KING;
    king.board[2][2] = GAME_BLACK;
    assert( value( &king, FEATURE_MOBILITY ) > 0.5 );
    assert( value( &king, FEATURE_PROMOTION ) == 0.5 );
    assert( value( &king, FEATURE_CAPTURES ) < 0.74 );
    king.board[1][5] = GAME_WHITE;
    king.board[2][4] = GAME_BLACK;
    assert( value( &king, FEATURE_CAPTURES ) > 0.85 );
    king.forced = (Coord){0, 0};
    assert( value( &king, FEATURE_CAPTURES ) < 0.74 );
    return 0;
}
