"""Копируем доску и ходы в Python. Состоянием владеет объект Game."""
import ctypes as ct
import sys
from pathlib import Path

SIDE = 6
CELLS = SIDE * SIDE
MAX_MOVES = 24
WHITE, BLACK, DRAW, PLAYING = 1, -1, 2, 0
ERROR = -2


class Move(ct.Structure):
    _fields_ = [("from_", ct.c_int), ("to", ct.c_int)]


name = {"win32": "game.dll", "darwin": "libgame.dylib"}.get(sys.platform, "libgame.so")
lib = ct.CDLL(str(Path(__file__).resolve().parents[1] / name))
handle = ct.c_void_p
integer = ct.c_int


def bind(function, result, *args):
    function.restype = result
    function.argtypes = args


bind(lib.game_create, handle)
bind(lib.game_free, None, handle)
bind(lib.game_board, integer, handle, ct.POINTER(integer), integer)
bind(lib.game_player, integer, handle)
bind(lib.game_forced, integer, handle)
bind(lib.game_result, integer, handle)
bind(lib.game_moves, integer, handle, ct.POINTER(Move), integer)
bind(lib.game_apply, integer, handle, integer, integer)


def checked(value):
    if value == ERROR:
        raise RuntimeError("Ошибка вызова библиотеки игры")
    return value


class Game:
    def __init__(self):
        self._ptr = lib.game_create()
        if not self._ptr:
            raise MemoryError("Не удалось создать игру")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    def close(self):
        if self._ptr:
            lib.game_free(self._ptr)
            self._ptr = None

    def board(self):
        cells = (integer * CELLS)()
        checked(lib.game_board(self._ptr, cells, CELLS))
        return list(cells)

    def player(self):
        return checked(lib.game_player(self._ptr))

    def forced(self):
        return checked(lib.game_forced(self._ptr))

    def result(self):
        return checked(lib.game_result(self._ptr))

    def moves(self):
        moves = (Move * MAX_MOVES)()
        count = checked(lib.game_moves(self._ptr, moves, MAX_MOVES))
        return [(m.from_, m.to) for m in moves[:count]]

    def apply(self, start, end):
        if not self._ptr:
            raise RuntimeError("Игра закрыта")
        if not (0 <= start < CELLS and 0 <= end < CELLS):
            return False
        return lib.game_apply(self._ptr, start, end) == 0
