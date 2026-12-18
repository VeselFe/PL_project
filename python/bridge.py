import ctypes

try:
    from game import SIZE
except ImportError:
    from game import SIZE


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


class CCoord( ctypes.Structure ):
    """Координаты клетки в формате структуры Coord из C"""

    _fields_ = [
        ("x", ctypes.c_int),
        ("y", ctypes.c_int),
    ]

class CMove( ctypes.Structure ):
    """Ход в формате структуры Move из C."""

    _fields_ = [
        ("from_", CCoord),
        ("to", CCoord),
    ]

class CGameState( ctypes.Structure ):
    """состояние игры в формате структуры GameState из C"""

    _fields_ = [
        ("board", (ctypes.c_int * SIZE) * SIZE),
        ("player", ctypes.c_int),
        ("forced", CCoord),
        ("quiet_turns", ctypes.c_int),
    ]


def game_to_c_state( game ):
    """создать копию состояния игры в формате для C"""
    c_state = CGameState()

    for (x, y), piece in game.board.items():
        c_state.board[y][x] = PIECE_CODES[piece]

    c_state.player = PLAYER_CODES[game.player]

    if( game.forced is None ):
        c_state.forced = CCoord(-1, -1)
    else:
        x, y = game.forced
        c_state.forced = CCoord(x, y)

    c_state.quiet_turns = game.quiet_turns

    return c_state


def request_c_move():
   """передать состояние C-агенту и запросить его ход"""
   raise NotImplementedError


def c_move_to_python( c_move ):
    """преобразовать ответ агента в ход Python"""
    return (
        (c_move.from_.x, c_move.from_.y),
        (c_move.to.x, c_move.to.y),
    )