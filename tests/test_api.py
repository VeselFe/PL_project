import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))
from game_api import Game, WHITE, BLACK, PLAYING

with Game() as game:
    board = game.board()
    assert len(board) == 36
    assert board.count(WHITE) == board.count(BLACK) == 6
    assert game.player() == WHITE and game.result() == PLAYING
    assert game.forced() == -1
    assert sorted(game.moves()) == [(7, 12), (7, 14), (9, 14), (9, 16), (11, 16)]
    assert not game.apply(7, 13)
    assert game.board() == board
    assert game.apply(7, 12)
    assert game.player() == BLACK and game.board()[12] == WHITE
    assert board[12] == 0  # Снимок не зависит от памяти C.

print("Python ctypes tests passed")
