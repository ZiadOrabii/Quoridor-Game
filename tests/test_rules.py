import unittest

from game.board import Board
from game.player import Player
from game.rules import get_valid_moves
from game.wall import Wall


class PawnMovementTests(unittest.TestCase):
    def setUp(self):
        self.board = Board()

    def test_pawn_moves_one_orthogonal_square_and_respects_edges(self):
        center = Player(0, 4, 4)
        other = Player(1, 0, 4)
        self.assertEqual(set(get_valid_moves(self.board, center, other)),
                         {(3, 4), (5, 4), (4, 3), (4, 5)})

        corner = Player(0, 0, 0)
        self.assertEqual(set(get_valid_moves(self.board, corner, other)),
                         {(0, 1), (1, 0)})

    def test_opponent_square_is_not_a_destination_and_straight_jump_is_allowed(self):
        mover = Player(0, 4, 4)
        opponent = Player(1, 4, 5)

        moves = get_valid_moves(self.board, mover, opponent)
        self.assertNotIn((4, 5), moves)
        self.assertIn((4, 6), moves)
        self.assertNotIn((3, 5), moves)
        self.assertNotIn((5, 5), moves)

    def test_blocked_straight_jump_allows_diagonal_jumps(self):
        mover = Player(0, 4, 4)
        opponent = Player(1, 4, 5)
        self.board.add_wall(Wall("V", 4, 5))

        moves = get_valid_moves(self.board, mover, opponent)
        self.assertNotIn((4, 6), moves)
        self.assertIn((3, 5), moves)
        self.assertIn((5, 5), moves)
        self.assertNotIn((4, 4), moves)

    def test_board_edge_blocks_jump_and_allows_side_steps(self):
        mover = Player(0, 4, 7)
        opponent = Player(1, 4, 8)

        moves = get_valid_moves(self.board, mover, opponent)
        self.assertNotIn((4, 9), moves)
        self.assertIn((3, 8), moves)
        self.assertIn((5, 8), moves)

    def test_wall_blocks_an_ordinary_pawn_step(self):
        mover = Player(0, 4, 4)
        opponent = Player(1, 0, 4)
        self.board.add_wall(Wall("H", 4, 3))

        moves = get_valid_moves(self.board, mover, opponent)
        self.assertNotIn((5, 4), moves)
        self.assertIn((3, 4), moves)


if __name__ == "__main__":
    unittest.main()
