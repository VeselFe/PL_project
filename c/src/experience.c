#include "experience.h"
#include <math.h>
#include <stdlib.h>

// Все признаки и оценка позиции считаются со стороны белых.
static void features( const GameState *state, double *values )
{
    for( int i = 0; i < FEATURE_COUNT; i++ )
    {
        values[i] = 0.0;
    }

    for( int y = 0; y < BOARD_SIZE; y++ )
    {
        for( int x = 0; x < BOARD_SIZE; x++ )
        {
            int piece = state->board[y][x];
            if( piece == GAME_EMPTY )
            {
                continue;
            }

            int side = piece > 0 ? 1 : -1;
            if( abs( piece ) == GAME_WHITE_KING )
            {
                values[1] += side;
            }
            else
            {
                values[0] += side;
                int progress = side == GAME_WHITE ? y : BOARD_SIZE - 1 - y;
                values[2] += side * progress / (double)( BOARD_SIZE - 1 );
            }

            if( x >= BOARD_SIZE / 2 - 1 && x <= BOARD_SIZE / 2 &&
                y >= BOARD_SIZE / 2 - 1 && y <= BOARD_SIZE / 2 )
            {
                values[3] += side;
            }
        }
    }
}

static double predict( const Experience *model, const double *values )
{
    double score = 0.0;
    for( int i = 0; i < FEATURE_COUNT; i++ )
    {
        score += model->weights[i] * values[i];
    }
    return 1.0 / ( 1.0 + exp( -score ) );
}

double experience_value( const Experience *model, const GameState *state )
{
    double values[FEATURE_COUNT];
    features( state, values );
    return predict( model, values );
}

// Одно обновление по среднему градиенту за завершённую партию.
int experience_learn( Experience *model, const GameState *history, int count, int result )
{
    if( !model || !history || count <= 0 ||
        ( result != GAME_WHITE_WIN && result != GAME_BLACK_WIN && result != GAME_DRAW ) )
    {
        return GAME_INVALID_ARGUMENT;
    }

    double target = result == GAME_DRAW ? 0.5 : ( result == GAME_WHITE_WIN );
    double gradient[FEATURE_COUNT] = {0};
    for( int i = 0; i < count; i++ )
    {
        double values[FEATURE_COUNT];
        features( &history[i], values );
        double error = target - predict( model, values );
        for( int j = 0; j < FEATURE_COUNT; j++ )
        {
            gradient[j] += error * values[j];
        }
    }

    const double learning_rate = 0.1;
    for( int j = 0; j < FEATURE_COUNT; j++ )
    {
        model->weights[j] += learning_rate * gradient[j] / count;
    }
    return GAME_OK;
}
