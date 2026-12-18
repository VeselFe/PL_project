import unittest
from copy import deepcopy

from python.game import BLACK, DRAW, WHITE, Game
from python.play import parse_square as cell


def move(start, end):
    return cell(start), cell(end)


def position(**pieces):
    return Game(board={cell(name): piece for name, piece in pieces.items()})


class GameTests(unittest.TestCase):
    def assert_rejected(self, game, attempt):
        before = deepcopy(game)
        self.assertFalse(game.apply(attempt))
        self.assertEqual(game, before)

    def test_initial_position(self):
        game = Game()
        expected = position(a1="w", c1="w", e1="w", b2="w", d2="w", f2="w",
                            a5="b", c5="b", e5="b", b6="b", d6="b", f6="b")
        self.assertEqual(game.board, expected.board)
        self.assertEqual(game.player, WHITE)
        self.assertIsNone(game.result)
        self.assertIsNone(game.forced)
        self.assertEqual(game.quiet_turns, 0)
        self.assertCountEqual(game.legal_moves(), [
            move("b2", "a3"), move("b2", "c3"), move("d2", "c3"),
            move("d2", "e3"), move("f2", "e3")])

    def test_steps(self):
        game = Game()
        self.assert_rejected(game, move("b2", "b3"))
        self.assert_rejected(game, move("a5", "b4"))
        self.assertTrue(game.apply(move("b2", "a3")))
        self.assertEqual(game.board[cell("a3")], WHITE)
        self.assertNotIn(cell("b2"), game.board)
        self.assertEqual(game.player, BLACK)
        self.assertTrue(game.apply(move("e5", "f4")))
        self.assertEqual(game.quiet_turns, 2)
        self.assert_rejected(game, move("a3", "b2"))

    def test_backward_capture_is_mandatory(self):
        game = position(c3="w", b2="B", f2="w")
        self.assertEqual(game.legal_moves(), [move("c3", "a1")])
        self.assert_rejected(game, move("f2", "e3"))
        self.assertTrue(game.apply(move("c3", "a1")))
        self.assertEqual(game.board[cell("a1")], "w")
        self.assertNotIn(cell("b2"), game.board)
        self.assertEqual(game.result, WHITE)
        self.assert_rejected(game, move("a1", "b2"))

    def test_chain_locks_piece(self):
        game = position(a1="w", f2="w", b2="b", b4="b", e3="b")
        game.quiet_turns = 79
        self.assertTrue(game.apply(move("a1", "c3")))
        self.assertEqual(game.player, WHITE)
        self.assertEqual(game.forced, cell("c3"))
        self.assertEqual(game.legal_moves(), [move("c3", "a5")])
        self.assert_rejected(game, move("f2", "d4"))
        self.assertTrue(game.apply(move("c3", "a5")))
        self.assertIsNone(game.forced)
        self.assertEqual(game.player, BLACK)
        self.assertEqual(game.quiet_turns, 0)

    def test_promotion_ends_chain(self):
        game = position(b4="w", c5="b", e5="b")
        self.assertTrue(game.apply(move("b4", "d6")))
        self.assertEqual(game.board[cell("d6")], "W")
        self.assertIsNone(game.forced)
        self.assertEqual(game.player, BLACK)
        self.assertIn(cell("e5"), game.board)

    def test_black_promotion_resets_counter(self):
        game = position(b2="b", f4="w")
        game.player = BLACK
        game.quiet_turns = 79
        self.assertTrue(game.apply(move("b2", "a1")))
        self.assertEqual(game.board[cell("a1")], "B")
        self.assertEqual(game.quiet_turns, 0)
        self.assertIsNone(game.result)

    def test_short_king(self):
        game = position(c3="W", f6="b")
        self.assertEqual(len(game.legal_moves()), 4)
        self.assert_rejected(game, move("c3", "a1"))
        self.assertTrue(game.apply(move("c3", "b2")))
        game = position(c3="W", d4="b")
        self.assertEqual(game.legal_moves(), [move("c3", "e5")])

    def test_blocked_player_loses(self):
        game = position(a1="w", b2="b", c3="b")
        self.assertEqual(game.legal_moves(), [])
        self.assertEqual(game.result, BLACK)
        game.quiet_turns = 80
        self.assertEqual(game.result, BLACK)

    def test_draw_at_80(self):
        game = position(a1="W", f6="B")
        game.quiet_turns = 79
        self.assertIsNone(game.result)
        self.assertTrue(game.apply(move("a1", "b2")))
        self.assertEqual(game.result, DRAW)
        self.assertEqual(game.legal_moves(), [])
        self.assert_rejected(game, move("f6", "e5"))


if __name__ == "__main__":
    unittest.main()
