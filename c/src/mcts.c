#include "mcts.h"
#include "game_rules.h"

#include <stdlib.h>
#include <float.h>
#include <math.h>

#define UCT_CONST 1

typedef struct MCTSNode
{
    GameState state;
    Move move;

    struct MCTSNode *parent;
    struct MCTSNode **children;

    Move *untried_moves;
    int untried_count;
    int child_count;
    int visits;

    double total_reward;
    double prior;
    double prior_weight;

} MCTSNode;

static MCTSNode *create_node( const GameState *state, MCTSNode *parent, Move move )
{
    if( state == NULL )
        return NULL;

    MCTSNode *node = calloc( 1, sizeof( MCTSNode ) );

    if( node == NULL )
        return NULL;

    node->state = *state;
    node->parent = parent;
    node->move = move;

    int move_count = 0;

    int status = game_get_legal_moves( state, NULL, 0, &move_count );

    if( status != GAME_OK )
    {
        free( node );
        return NULL;
    }

    if( move_count == 0 )
        return node;

    node->children = calloc( move_count, sizeof(MCTSNode *) );
    node->untried_moves = malloc( move_count * sizeof(Move) );

    if( node->children == NULL || node->untried_moves == NULL )
    {
        free( node->children );
        free( node->untried_moves );
        free( node );

        return NULL;
    }

    status = game_get_legal_moves(
        state,
        node->untried_moves,
        move_count,
        &node->untried_count
    );

    if( status != GAME_OK )
    {
        free( node->children );
        free( node->untried_moves );
        free( node );

        return NULL;
    }

    return node;
}

static void free_tree( MCTSNode *node )
{
    if( node == NULL )
    {
        return;
    }

    for( int i = 0; i < node->child_count; i++ )
    {
        free_tree( node->children[i] );
    }

    free( node->children );
    free( node->untried_moves );
    free( node );
}

static MCTSNode *expand_node( MCTSNode *node, const Experience *model )
{
    if( node == NULL || node->untried_count == 0 )
    {
        return NULL;
    }

    // выбираем случайный неисследованный ход для изучения без изменения начального состояния
    int index = rand() % node->untried_count;
    Move move = node->untried_moves[index];
    GameState new_state = node->state;
    int status = game_apply_move( &new_state, move );

    if( status != GAME_OK )
    {
        return NULL;
    }

    MCTSNode *child = create_node( &new_state, node, move );

    if( child == NULL )
    {
        return NULL;
    }

    if( model != NULL &&  model->games_played > 0 && child->untried_count > 0 )
    {
        double value = experience_value( model, &new_state );

        if( node->state.player == GAME_WHITE )
            child->prior = value;
        else
            child->prior = 1.0 - value;

        child->prior_weight = EXPERIENCE_WEIGHT;
    }

    node->children[node->child_count] = child;
    node->child_count++;

    node->untried_count--;
    node->untried_moves[index] = node->untried_moves[node->untried_count];

    return child;
}

static int simulate_game( const GameState *state, int *result )
{
    if( state == NULL || result == NULL )
        return GAME_INVALID_ARGUMENT;

    GameState simulation = *state;

    Move moves[GAME_MAX_MOVES];
    int move_count;
    int status;

    while( 1 )
    {
        status = game_get_result( &simulation, result );

        if( status != GAME_OK )
            return status;

        if( *result != GAME_ONGOING )
            return GAME_OK;

        status = game_get_legal_moves(
            &simulation,
            moves,
            GAME_MAX_MOVES,
            &move_count
        );

        if( status != GAME_OK )
            return status;

        if( move_count == 0 )
            return GAME_INVALID_ARGUMENT;

        int random_index = rand() % move_count;

        status = game_apply_move(
            &simulation,
            moves[random_index]
        );

        if( status != GAME_OK )
            return status;
    }
}

static double calculate_node_value( const MCTSNode *node )
{
    double reward = node->total_reward + node->prior_weight * node->prior;
    double visits = node->visits + node->prior_weight;

    if( visits == 0 )
    {
        return 0.5;
    }

    return reward / visits;
}

static double calculate_uct( const MCTSNode *node )
{
    if( node->visits == 0 )
    {
        return DBL_MAX;
    }

    double knowledge = calculate_node_value( node );
    double exploration = UCT_CONST * sqrt( log( node->parent->visits ) / node->visits );

    return knowledge + exploration;
}

static MCTSNode *select_node( MCTSNode *node )
{
    if( node == NULL )
    {
        return NULL;
    }

    while( node->untried_count == 0 && node->child_count > 0 )
    {
        double best_uct = -DBL_MAX;
        MCTSNode *best_child = NULL;

        for( int i = 0; i < node->child_count; i++ )
        {
            MCTSNode *child = node->children[i];

            double uct = calculate_uct( child );

            if( uct > best_uct )
            {
                best_uct = uct;
                best_child = child;
            }
        }

        if( best_child == NULL )
        {
            return NULL;
        }

        node = best_child;
    }

    return node;
}

static double calculate_reward( int player, GameResult result )
{
    if( result == GAME_DRAW )   
        return 0.5;
    else if( player == GAME_WHITE && result == GAME_WHITE_WIN ) 
        return 1.0;
    else if( player == GAME_BLACK && result == GAME_BLACK_WIN ) 
        return 1.0;

    return 0.0;
}


static void backpropagate( MCTSNode *node, GameResult result )
{
    while( node != NULL )
    {
        node->visits++;

        int player;
        if( node->parent != NULL )
            player = node->parent->state.player;
        else
            player = node->state.player;

        node->total_reward += calculate_reward( player, result );
        node = node->parent;
    }
}

static int best_move( const MCTSNode *root, Move *out_move )
{
    if( root == NULL || out_move == NULL )
    {
        return GAME_INVALID_ARGUMENT;
    }

    double best_reward = -1.0;
    const MCTSNode *best_child = NULL;
    for( int i = 0; i < root->child_count; i++ )
    {
        const MCTSNode *child = root->children[i];

        if( child->visits == 0 )
        {
            continue;
        }

        double average_reward = calculate_node_value( child );;

        if( average_reward > best_reward )
        {
            best_reward = average_reward;
            best_child = child;
        }
    }

    if( best_child == NULL )
    {
        return MCTS_NO_MOVE;
    }

    *out_move = best_child->move;

    return GAME_OK;
}

int mcts_search( const GameState *state, int iterations, const Experience *model, Move *out_move )
{
    if( state == NULL || out_move == NULL || iterations <= 0 )
    {
        return GAME_INVALID_ARGUMENT;
    }

    Move empty_move = { .from = {-1, -1}, .to = {-1, -1} };
    MCTSNode *root = create_node( state, NULL, empty_move );

    if( root == NULL )
    {
        return MCTS_SEARCH_ERROR;
    }
    if( root->untried_count == 0 )
    {
        free_tree( root );
        return MCTS_NO_MOVE;
    }

    int status = GAME_OK;

    for( int i = 0; i < iterations; i++ )
    {
        MCTSNode *node = select_node( root );

        if( node == NULL )
        {
            status = MCTS_SEARCH_ERROR;
            break;
        }
        if( node->untried_count > 0 )
        {
            node = expand_node( node, model );

            if( node == NULL )
            {
                status = MCTS_SEARCH_ERROR;
                break;
            }
        }

        int result;
        status = simulate_game( &node->state, &result );
        if( status != GAME_OK )
        {
            break;
        }
        backpropagate( node, result );
    }

    if( status == GAME_OK )
    {
        status = best_move( root, out_move );
    }
    free_tree( root );

    return status;
}