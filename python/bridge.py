import ctypes
from game import SIZE

CELL_COUNT = SIZE ** 2

PIECE_CODES = {
    "w": 1,   
    "b": -1,  
    "W": 2,   
    "B": -2,  
}

PLAYER_CODES = {
    "w": 1,
    "b": -1,
}


class CGameState( ctypes.Structure ):
    _fields_ = [
        ("board", (ctypes.c_int * SIZE) *SIZE),
        ("player", ctypes.c_int),
        ("forced", ctypes.c_int),
        ("quiet_turns", ctypes.c_int)
    ]


def game_to_c_state( game ):
    """создает C-представление состояния игры"""

    c_state = CGameState()

    for (x, y), piece in game.board.items():
        index = y * SIZE + x
        c_state.board[index] = PIECE_CODES[piece]

    c_state.player = PLAYER_CODES[game.player]

    if game.forced is None:
        c_state.forced = -1
    else:
        x, y = game.forced
        c_state.forced = y * SIZE + x

    c_state.quiet_turns = game.quiet_turns

    return c_state

def request_c_move(state):
    """Передать состояние C-агенту и запросить его ход."""
    raise NotImplementedError


def c_move_to_python(response):
    """Преобразовать ответ агента в ход Python."""
    raise NotImplementedError
