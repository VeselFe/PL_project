#include "game_rules.h"

#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

static bool inside( Coord pos )
{
    return pos.x >= 0 && pos.x < BOARD_SIZE && pos.y >= 0 && pos.y < BOARD_SIZE;
}

static bool same_square( Coord a, Coord b )
{
    return a.x == b.x && a.y == b.y;
}

static bool valid_state( const GameState* state )
{
    if( !state || (state->player != GAME_WHITE && state->player != GAME_BLACK) || state->quiet_turns < 0 )
        return false;

    for( int y = 0; y < BOARD_SIZE; y++ ) 
    {
        for( int x = 0; x < BOARD_SIZE; x++ ) 
        {
            int piece = state->board[y][x];
            if( piece < GAME_BLACK_KING || piece > GAME_WHITE_KING )
                return false;
        }
    }

    Coord forced = state->forced;
    if( same_square(forced, (Coord){-1, -1}) )
        return true;
    return inside( forced ) && state->board[forced.y][forced.x] * state->player > 0;
}

static int jumps( const GameState* state, Coord from, Move* moves )
{
    int count = 0;
    bool king = (abs( state->board[from.y][from.x] ) == 2);

    for( int dx = -1; dx <= 1; dx += 2 ) 
    {
        for( int dy = -1; dy <= 1; dy += 2 ) 
        {
            Coord pos = {from.x + dx, from.y + dy};

            while( king && inside( pos ) && state->board[pos.y][pos.x] == GAME_EMPTY )
            {
                pos.x += dx;
                pos.y += dy;
            }

            // проверяем наличие фигуры противника
            if( !inside( pos ) || state->board[pos.y][pos.x] * state->player >= 0 )
            {
                continue;
            }

            Coord to = {pos.x + dx, pos.y + dy};

            // поиск возможных клеток приземления за съеденной фигурой
            while( inside( to ) && state->board[to.y][to.x] == GAME_EMPTY )
            {
                moves[count++] = (Move){from, to};

                if( !king )
                {
                    break;
                }

                to.x += dx;
                to.y += dy;
            }
        }
    }

    return count;
}

static int steps( const GameState *state, Coord from, Move *moves )
{
    int count = 0;
    bool king = abs( state->board[from.y][from.x] ) == 2;

    for( int dy = -1; dy <= 1; dy += 2 )
    {
        if( !king && dy != state->player )
            continue;
        for( int dx = -1; dx <= 1; dx += 2 )
        {
            Coord to = {from.x + dx, from.y + dy};

            while( inside( to ) && state->board[to.y][to.x] == GAME_EMPTY )
            {
                moves[count++] = (Move){from, to};

                if( !king )
                {
                    break;
                }

                to.x += dx;
                to.y += dy;
            }
        }
    }
    return count;
}

// пока без учёта счётчика ничьей
static int position_moves( const GameState* state, Move* moves )
{
    if( state->forced.x != -1 )
        return jumps( state, state->forced, moves );

    // Простые ходы разрешены только если не обязан есть прямо сейчас
    int count = 0;
    for( int pass = 0; pass < 2 && count == 0; pass++ ) 
    {
        for( int y = 0; y < BOARD_SIZE; y++ ) 
        {
            for( int x = 0; x < BOARD_SIZE; x++ ) 
            {
                if( state->board[y][x] * state->player <= 0 )
                    continue;
                Coord from = {x, y};
                if( pass == 0 )
                    count += jumps(state, from, moves + count);
                else
                    count += steps(state, from, moves + count);
            }
        }
    }
    return count;
}

int game_get_legal_moves( const GameState* state, Move* moves, int capacity, int* move_count )
{
    if( !move_count || capacity < 0 || (!moves && capacity != 0) || !valid_state(state) )
        return GAME_INVALID_ARGUMENT;

    Move list[GAME_MAX_MOVES];
    int count = state->quiet_turns >= GAME_DRAW_LIMIT ? 0 : position_moves(state, list);
    *move_count = count;
    if( !moves )
        return GAME_OK;
    if( capacity < count )
        return GAME_INSUFFICIENT_CAPACITY;

    memcpy(moves, list, count * sizeof(Move));
    return GAME_OK;
}

int game_get_result( const GameState* state, int* result )
{
    if( !result || !valid_state( state ) )
        return GAME_INVALID_ARGUMENT;

    Move list[GAME_MAX_MOVES];
    if( position_moves( state, list ) == 0 )
        *result = state->player == GAME_WHITE ? GAME_BLACK_WIN : GAME_WHITE_WIN;
    else if( state->quiet_turns >= GAME_DRAW_LIMIT )
        *result = GAME_DRAW;
    else
        *result = GAME_ONGOING;
    return GAME_OK;
}

static bool legal_move( const GameState* state, Move move ) 
{
    if( state->quiet_turns >= GAME_DRAW_LIMIT )
        return false;

    Move list[GAME_MAX_MOVES];
    int count = position_moves(state, list);
    for( int i = 0; i < count; i++ ) 
    {
        if( same_square( list[i].from, move.from ) && same_square( list[i].to, move.to ) )
            return true;
    }
    return false;
}

int game_apply_move( GameState* state, Move move )
{
    Coord from = move.from;
    Coord to = move.to;
    if( !inside( from ) || !inside( to ) || !valid_state( state ) )
        return GAME_INVALID_ARGUMENT;
    if( !legal_move( state,  move ) )
        return GAME_ILLEGAL_MOVE;

    int piece = state->board[from.y][from.x];
    int last_row = state->player == GAME_WHITE ? BOARD_SIZE - 1 : 0;
    bool promoted = (piece == state->player) && (to.y == last_row);
    bool capture = false;

    // направление движения
    int dx = to.x > from.x ? 1 : -1;
    int dy = to.y > from.y ? 1 : -1;

    // Ищем съеденную фигуру между началом и концом хода
    for( int x = from.x + dx, y = from.y + dy; x != to.x; x += dx, y += dy )
    {
        if( state->board[y][x] != GAME_EMPTY )
        {
            state->board[y][x] = GAME_EMPTY;
            capture = true;
            break;
        }
    }

    // перемещение
    state->board[from.y][from.x] = GAME_EMPTY;
    state->board[to.y][to.x] = promoted ? 2 * piece : piece;

    // обновление счётчика ничьей
    state->quiet_turns = capture || promoted ? 0 : state->quiet_turns + 1;

    // проверка продолжения взятия
    Move next[2 * (BOARD_SIZE - 1)];
    if( capture && !promoted && jumps( state, to, next ) > 0 )  
    {
        state->forced = to;
    } 
    else 
    {
        state->forced = (Coord){-1, -1};
        state->player = -state->player;
    }
    return GAME_OK;
}
