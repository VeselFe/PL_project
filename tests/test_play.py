import unittest
from io import StringIO
from unittest.mock import patch

from python.game import Game
from python.play import play


class ConsoleTests(unittest.TestCase):
    def run_game(self, commands):
        with patch("builtins.input", side_effect=commands), patch("sys.stdout", new_callable=StringIO) as output:
            play()
            return output.getvalue()

    def test_input_and_exit(self):
        text = self.run_game(["g7", "b2 b3", "b2 a3", "q"])
        self.assertIn("Введите две клетки", text)
        self.assertIn("Недопустимый ход", text)
        self.assertIn("Ходят чёрные", text)

    def test_chain_and_win(self):
        game = Game(board={(0, 0): "w", (1, 1): "b", (3, 3): "b"})
        with patch("python.play.Game", return_value=game):
            text = self.run_game(["a1 c3", "c3 e5"])
        self.assertIn("Продолжите взятие с клетки c3", text)
        self.assertIn("Победили белые", text)
