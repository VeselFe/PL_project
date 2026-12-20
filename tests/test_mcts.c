#include <assert.h>
// Включаем реализацию только в тесте для доступа к внутренним функциям.
#include "../c/src/mcts.c"

int main( void )
{
    MCTSNode root = {.state.player = GAME_WHITE};
    MCTSNode first = {.parent = &root, .state.player = GAME_WHITE};
    MCTSNode second = {.parent = &first, .state.player = GAME_BLACK};
    MCTSNode reply = {.parent = &second, .state.player = GAME_WHITE};

    backpropagate( &reply, GAME_WHITE_WIN );
    assert( root.total_reward == 1 && first.total_reward == 1 );
    assert( second.total_reward == 1 && reply.total_reward == 0 );
    backpropagate( &reply, GAME_DRAW );
    assert( first.visits == 2 && second.visits == 2 && root.visits == 2 );
    assert( first.total_reward == 1.5 && reply.total_reward == 0.5 );

    GameState state = {.player = GAME_WHITE, .forced = {-1, -1}};
    state.board[0][0] = GAME_WHITE;
    Experience model = {0};
    assert( experience_learn( &model, &state, 1, GAME_WHITE_WIN ) == GAME_OK );
    assert( experience_value( &model, &state ) > 0.5 );
    assert( experience_learn( &model, &state, 1, GAME_ONGOING ) == GAME_INVALID_ARGUMENT );
    return 0;
}
