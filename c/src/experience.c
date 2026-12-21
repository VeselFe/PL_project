#include "experience.h"
#include "constants.h"

#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>

#define EXPERIENCE_VERSION 2
#define LEARNING_RATE 0.1

typedef struct
{
    int mobility;
    int targets;
    int promotions;
} MoveStats;

// Считаем фигуры, а не варианты приземления дамки за одной жертвой.
static MoveStats move_stats( const GameState *state, int player )
{
    GameState position = *state;
    if( player != state->player )
    {
        position.player = player;
        position.forced = (Coord){-1, -1};
    }

    MoveStats stats = {0};
    Move moves[GAME_MAX_MOVES];
    if( game_get_legal_moves( &position, moves, GAME_MAX_MOVES, &stats.mobility ) != GAME_OK )
    {
        return (MoveStats){0};
    }

    int attacked[BOARD_SIZE][BOARD_SIZE] = {0};
    int promoting[BOARD_SIZE][BOARD_SIZE] = {0};
    int last_row = player == GAME_WHITE ? BOARD_SIZE - 1 : 0;

    for( int i = 0; i < stats.mobility; i++ )
    {
        Coord from = moves[i].from;
        Coord to = moves[i].to;
        if( to.y == last_row && position.board[from.y][from.x] == player &&
            !promoting[from.y][from.x] )
        {
            promoting[from.y][from.x] = 1;
            stats.promotions++;
        }

        int dx = to.x > from.x ? 1 : -1;
        int dy = to.y > from.y ? 1 : -1;
        int y = from.y + dy;
        for( int x = from.x + dx; x != to.x; x += dx, y += dy )
        {
            if( position.board[y][x] != GAME_EMPTY && !attacked[y][x] )
            {
                attacked[y][x] = 1;
                stats.targets++;
            }
        }
    }
    return stats;
}

static void extract_features( const GameState *state, double *features )
{
    // инициализация признаков
    for( int i = 0; i < FEATURE_COUNT; i++ )
    {
        features[i] = 0.0;
    }

    int center_min = BOARD_SIZE / 2 - 1;
    int center_max = BOARD_SIZE / 2;

    for( int y = 0; y < BOARD_SIZE; y++ )
    {
        for( int x = 0; x < BOARD_SIZE; x++ )
        {
            int piece = state->board[y][x];

            if( piece == GAME_EMPTY )
                continue;

            int color = piece > 0 ? GAME_WHITE : GAME_BLACK;

            if( abs(piece) == GAME_WHITE_KING )
            {
                features[FEATURE_KINGS] += color; // материальное преимущество
            }
            else
            {
                features[FEATURE_PIECES] += color;  // преимущество по обычным шашкам
                int distance = color == GAME_WHITE ? y : BOARD_SIZE - 1 - y;
                double progress = (double) distance / (BOARD_SIZE - 1);
                features[FEATURE_ADVANCEMENT] += color * progress; // преимущество по продвижению по доске
            }

            // Контроль центра
            if( x >= center_min && x <= center_max &&
                y >= center_min && y <= center_max )
            {
                features[FEATURE_CENTER] += color;
            }
        }
    }

    // Все признаки заданы с точки зрения белых. Угрозы соперника
    // оцениваем на той же доске, как если бы очередь перешла к нему.
    int turn = state->player;
    MoveStats active = move_stats( state, turn );
    MoveStats opponent = move_stats( state, -turn );
    features[FEATURE_TURN] = turn;
    features[FEATURE_MOBILITY] = turn * (active.mobility - opponent.mobility) /
        (1.0 + active.mobility + opponent.mobility);
    features[FEATURE_CAPTURES] = turn * active.targets;
    features[FEATURE_THREATS] = -turn * opponent.targets;
    features[FEATURE_PROMOTION] = turn * (active.promotions - opponent.promotions);
}

static double predict( const Experience *model, const double *features )
{
    double score = 0.0;
    for( int i = 0; i < FEATURE_COUNT; i++ )
        score += model->weights[i] * features[i];

    // конвертируем в отрезок от 0 до 1 с помощью сигмоиды 
    return 1.0 / (1.0 + exp( -score ));
}

int experience_learn( Experience *model, const GameState *history, int count, GameResult result )
{
    if( model == NULL || history == NULL || count <= 0 )
    {
        return EXPERIENCE_INVALID_ARGUMENT;
    }

    double reward;

    if( result == GAME_WHITE_WIN )
    {
        reward = 1.0;
    }
    else if( result == GAME_BLACK_WIN )
    {
        reward = 0.0;
    }
    else if( result == GAME_DRAW )
    {
        reward = 0.5;
    }
    else
    {
        return EXPERIENCE_INVALID_ARGUMENT;
    }

    double gradient[FEATURE_COUNT] = {0};
    double features[FEATURE_COUNT];

    // Накопление поправок по всей партии
    for( int i = 0; i < count; i++ )
    {
        extract_features( &history[i], features );

        double prediction = predict( model, features );
        double error = reward - prediction;

        for( int j = 0; j < FEATURE_COUNT; j++ )
        {
            gradient[j] += error * features[j];
        }
    }
    Experience updated = *model;
    for( int i = 0; i < FEATURE_COUNT; i++ )    // Обновление весов
    {
        updated.weights[i] += LEARNING_RATE * gradient[i] / count;
        if( !isfinite( updated.weights[i] ) )
            return EXPERIENCE_NUMERIC_ERROR;
    }

    if( updated.games_played == UINT64_MAX )
    {
        return EXPERIENCE_NUMERIC_ERROR;
    }

    updated.games_played++;
    *model = updated;

    return GAME_OK;
}

double experience_value( const Experience *model, const GameState *state )
{
    if( model == NULL || state == NULL )
    {
        return 0.5;
    }

    double features[FEATURE_COUNT];
    extract_features( state, features );
    
    return predict( model, features );
}

int experience_save( const Experience *model, const char *filename )
{
    if( model == NULL || filename == NULL )
    {
        return EXPERIENCE_INVALID_ARGUMENT;
    }

    FILE *file = fopen( filename, "wb" );

    if( file == NULL )
    {
        return EXPERIENCE_FILE_ERROR;
    }

    const char magic[4] = {'M', 'C', 'T', 'S'};
    uint32_t version = EXPERIENCE_VERSION;
    uint32_t board_size = BOARD_SIZE;
    uint32_t feature_count = FEATURE_COUNT;

    int status = GAME_OK;

    if( fwrite( magic, sizeof( char ), 4, file ) != 4 ||
        fwrite( &version, sizeof( version ), 1, file ) != 1 ||
        fwrite( &board_size, sizeof( board_size ), 1, file ) != 1 ||
        fwrite( &feature_count, sizeof( feature_count ), 1, file ) != 1 ||
        fwrite( &model->games_played, sizeof( uint64_t ), 1, file ) != 1 ||
        fwrite( model->weights, sizeof( double ), FEATURE_COUNT, file ) != FEATURE_COUNT )
    {
        status = EXPERIENCE_FILE_ERROR;
    }

    if( fclose( file ) != 0 )
    {
        status = EXPERIENCE_FILE_ERROR;
    }

    return status;
}

int experience_load( Experience *model, const char *filename )
{
    if( model == NULL || filename == NULL )
    {
        return EXPERIENCE_INVALID_ARGUMENT;
    }

    FILE *file = fopen( filename, "rb" );

    if( file == NULL )
    {
        return EXPERIENCE_FILE_ERROR;
    }

    char magic[4];
    uint32_t version;
    uint32_t board_size;
    uint32_t feature_count;
    Experience loaded = {0};

    if( fread( magic, sizeof( char ), 4, file ) != 4 ||
        fread( &version, sizeof( version ), 1, file ) != 1 ||
        fread( &board_size, sizeof( board_size ), 1, file ) != 1 ||
        fread( &feature_count, sizeof( feature_count ), 1, file ) != 1 )
    {
        fclose( file );
        return EXPERIENCE_FILE_ERROR;
    }

    if( memcmp( magic, "MCTS", 4 ) != 0 || version != EXPERIENCE_VERSION || board_size != BOARD_SIZE || feature_count != FEATURE_COUNT )// Проверка совместимости
    {
        fclose( file );
        return EXPERIENCE_FORMAT_ERROR;
    }

    // Чтение накопленного опыта
    if( fread( &loaded.games_played, sizeof( uint64_t ), 1, file ) != 1 ||
        fread( loaded.weights, sizeof( double ), FEATURE_COUNT, file ) != FEATURE_COUNT )
    {
        fclose( file );
        return EXPERIENCE_FILE_ERROR;
    }

    if( fclose( file ) != 0 )
        return EXPERIENCE_FILE_ERROR;
    for( int i = 0; i < FEATURE_COUNT; i++ )
        if( !isfinite( loaded.weights[i] ) )
            return EXPERIENCE_NUMERIC_ERROR;
        

    *model = loaded;

    return GAME_OK;
}
