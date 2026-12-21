import ctypes
from pathlib import Path

from functools import lru_cache

from .game import SIZE, WHITE, BLACK, DRAW
from os import fsencode

RESULT_CODES = {WHITE: 11, BLACK: 12, DRAW: 13}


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


def c_move_to_python( c_move ):
    """преобразовать ответ агента в ход Python"""

    return (
        (c_move.from_.x, c_move.from_.y),
        (c_move.to.x, c_move.to.y),
    )

@lru_cache( maxsize=1 )
def load_data_layer():
    """загрузка DLL"""

    library_path = Path(__file__).resolve().parent.parent / "data_layer.dll"
    library = ctypes.CDLL( str(library_path) )

    library.data_layer_request_move.argtypes = [
        ctypes.POINTER( CGameState ),
        ctypes.POINTER( CMove ),
    ]
    library.data_layer_request_move.restype = ctypes.c_int


    library.data_layer_request_move_ex.argtypes = [
        ctypes.POINTER(CGameState),
        ctypes.c_int,
        ctypes.c_int,
        ctypes.POINTER(CMove),
    ]
    library.data_layer_request_move_ex.restype = ctypes.c_int

    library.data_layer_learn.argtypes = [
        ctypes.POINTER(CGameState), ctypes.c_int, ctypes.c_int,
    ]
    library.data_layer_learn.restype = ctypes.c_int

    library.data_layer_save.argtypes = [ctypes.c_char_p]
    library.data_layer_save.restype = ctypes.c_int
    library.data_layer_load.argtypes = [ctypes.c_char_p]
    library.data_layer_load.restype = ctypes.c_int

    library.data_layer_reset.argtypes = []
    library.data_layer_reset.restype = None
    library.data_layer_games_played.argtypes = []
    library.data_layer_games_played.restype = ctypes.c_uint64

    library.data_layer_set_seed.argtypes = [ctypes.c_uint]
    library.data_layer_set_seed.restype = None

    return library

def set_seed( seed ):
    """Инициализация генератора случайных чисел в C."""
    load_data_layer().data_layer_set_seed(seed)

def _check_status( status, operation ):
    if status != 0:
        raise RuntimeError(f"{operation}. Код ошибки C {status}")


def request_c_move( game, iterations=1000, use_experience=True ):
    """Запросить ход MCTS с опытом или без него."""
    if type(iterations) is not int or not 1 <= iterations <= 2147483647:
        raise ValueError("Число итераций должно быть положительным и помещаться в int")

    state = game_to_c_state(game)
    move = CMove()
    status = load_data_layer().data_layer_request_move_ex(
        ctypes.byref(state), iterations, int(bool(use_experience)), ctypes.byref(move)
    )
    _check_status(status, "Не удалось получить ход")
    return c_move_to_python(move)


def learn_from_game( history, result ):
    """Передать снимки CGameState перед каждым действием завершённой партии."""
    if result not in RESULT_CODES:
        raise ValueError("Нужен результат завершённой партии")
    if not history:
        raise ValueError("История партии пуста")

    count = len(history)
    states = (CGameState * count)(*history)
    status = load_data_layer().data_layer_learn(states, count, RESULT_CODES[result])
    _check_status(status, "Не удалось обучить модель")


def _encode_path( filename ):
    path = fsencode(filename)
    if not path or b'\x00' in path:
        raise ValueError("Недопустимое имя файла")
    return path


def save_experience( filename ):
    status = load_data_layer().data_layer_save(_encode_path(filename))
    _check_status(status, f"Не удалось сохранить модель в {filename}")


def load_experience( filename ):
    status = load_data_layer().data_layer_load(_encode_path(filename))
    _check_status(status, f"Не удалось загрузить модель из {filename}")


def reset_experience():
    """Сбросить только модель в памяти."""
    load_data_layer().data_layer_reset()


def get_games_played():
    return load_data_layer().data_layer_games_played()
