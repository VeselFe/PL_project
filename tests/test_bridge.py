import ctypes
from pathlib import Path

from game import Game
from bridge import CGameState, game_to_c_state


library_path = Path(__file__).resolve().parent.parent / "data_layer.dll"
library = ctypes.CDLL(str(library_path))

# Тип указателя на наше C-представление игры.
state_pointer = ctypes.POINTER(CGameState)

# Объявляем типы аргументов и результата каждой C-функции.
library.data_layer_get_player.argtypes = [state_pointer]
library.data_layer_get_player.restype = ctypes.c_int

library.data_layer_get_cell.argtypes = [state_pointer, ctypes.c_int]
library.data_layer_get_cell.restype = ctypes.c_int

library.data_layer_get_forced.argtypes = [state_pointer]
library.data_layer_get_forced.restype = ctypes.c_int

library.data_layer_get_quiet_turns.argtypes = [state_pointer]
library.data_layer_get_quiet_turns.restype = ctypes.c_int


# Создаём специальное состояние для проверки всех полей.
game = Game()
game.board = {
    (0, 0): "w",
    (2, 3): "b",
    (4, 4): "W",
    (5, 5): "B",
}
game.player = "b"
game.forced = (2, 3)
game.quiet_turns = 12

c_state = game_to_c_state(game)
state_address = ctypes.byref(c_state)

# Проверяем клетки с фигурами и пустую клетку.
expected_cells = {
    (0, 0): 1,
    (2, 3): -1,
    (4, 4): 2,
    (5, 5): -2,
    (1, 0): 0,
}

for (x, y), expected in expected_cells.items():
    index = y * 6 + x
    actual = library.data_layer_get_cell(state_address, index)
    assert actual == expected, f"Клетка {(x, y)}: ожидалось {expected}, получено {actual}"

assert library.data_layer_get_player(state_address) == -1
assert library.data_layer_get_forced(state_address) == 20
assert library.data_layer_get_quiet_turns(state_address) == 12

# Проверяем значения для отсутствующей обязательной шашки.
game.forced = None
c_state_without_forced = game_to_c_state(game)

assert library.data_layer_get_forced(
    ctypes.byref(c_state_without_forced)
) == -1

# Проверяем ошибки некорректного индекса и пустого указателя.
assert library.data_layer_get_cell(state_address, -1) == 100
assert library.data_layer_get_cell(state_address, 36) == 100
assert library.data_layer_get_player(None) == 100

print("Все проверки передачи состояния прошли успешно.")