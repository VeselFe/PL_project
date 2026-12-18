import ctypes
from pathlib import Path

from python.game import Game
from python.bridge import CGameState, game_to_c_state


library_path = Path(__file__).resolve().parent.parent / "data_layer.dll"

library = ctypes.CDLL(str(library_path))

library.data_layer_get_player.argtypes = [
    ctypes.POINTER(CGameState),
]

library.data_layer_get_player.restype = ctypes.c_int

game = Game()
c_state = game_to_c_state(game)

# Передаём в C адрес структуры.
player = library.data_layer_get_player(ctypes.byref(c_state))

print("Игрок в Python:", game.player)
print("Игрок, полученный из C:", player)