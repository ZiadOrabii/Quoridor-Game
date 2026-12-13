import unittest

from game.board import Board
from game.wall import Wall


class BoardWallBlockingTests(unittest.TestCase):
    def test_horizontal_wall_blocks_two_vertical_edges(self):
        board = Board()
        board.add_wall(Wall("H", 4, 3))

        self.assertFalse(board.can_step(4, 3, 5, 3))
        self.assertFalse(board.can_step(4, 4, 5, 4))
        self.assertTrue(board.can_step(4, 2, 5, 2))

    def test_vertical_wall_blocks_two_horizontal_edges(self):
        board = Board()
        board.add_wall(Wall("V", 3, 4))

        self.assertFalse(board.can_step(3, 4, 3, 5))
        self.assertFalse(board.can_step(4, 4, 4, 5))
        self.assertTrue(board.can_step(5, 4, 5, 5))

    def test_steps_cannot_leave_board(self):
        board = Board()
        self.assertFalse(board.can_step(0, 0, -1, 0))
        self.assertFalse(board.can_step(8, 8, 8, 9))
        self.assertTrue(board.can_step(0, 0, 0, 1))

    def test_wall_index_is_updated_on_add_and_remove(self):
        board = Board()
        wall = Wall("H", 2, 2)

        board.add_wall(wall)
        self.assertTrue(board.has_wall("H", 2, 2))
        board.remove_wall(wall)
        self.assertFalse(board.has_wall("H", 2, 2))
        self.assertEqual(board.walls, [])


if __name__ == "__main__":
    unittest.main()
