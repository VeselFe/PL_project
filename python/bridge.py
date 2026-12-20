import ctypes
from pathlib import Path

from functools import lru_cache

from .game import SIZE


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


class Experience(ctypes.Structure):
    _fields_ = [("weights", ctypes.c_double * 4)]


def request_c_move(game, model=None, iterations=1000):
    """передача состояния на си и обработка ответа"""

    library = load_data_layer()

    # Создаём C-представление состояния и структуру ответа
    c_state = game_to_c_state( game )
    c_move = CMove()

    # Передаём C-функции адреса обеих структур.
    status = library.mcts_search_with_model(
        ctypes.byref(c_state), iterations, ctypes.byref(c_move),
        ctypes.byref(model) if model is not None else None,
    )

    if( status != 0 ):
        raise RuntimeError(f"Ошибка запроса хода у C-агента: {status}")

    return c_move_to_python( c_move )


def c_move_to_python( c_move ):
    """преобразовать ответ агента в ход Python"""

    return (
        (c_move.from_.x, c_move.from_.y),
        (c_move.to.x, c_move.to.y),
    )

@lru_cache(maxsize=1)
def load_data_layer():
    """загрузка DLL"""

    library_path = Path(__file__).resolve().parent.parent / "data_layer.dll"
    library = ctypes.CDLL( str(library_path) )

    library.data_layer_request_move.argtypes = [
        ctypes.POINTER( CGameState ),
        ctypes.POINTER( CMove ),
    ]
    library.data_layer_request_move.restype = ctypes.c_int

    library.mcts_search_with_model.argtypes = [
        ctypes.POINTER(CGameState), ctypes.c_int, ctypes.POINTER(CMove),
        ctypes.POINTER(Experience),
    ]
    library.mcts_search_with_model.restype = ctypes.c_int
    library.experience_learn.argtypes = [
        ctypes.POINTER(Experience), ctypes.POINTER(CGameState),
        ctypes.c_int, ctypes.c_int,
    ]
    library.experience_learn.restype = ctypes.c_int
    library.mcts_seed.argtypes = [ctypes.c_uint]
    library.mcts_seed.restype = None
    return library

