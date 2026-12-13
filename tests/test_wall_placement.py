import unittest

from game.board import Board
from game.pathfinding import bfs_path_exists
from game.player import Player
from game.rules import get_valid_walls, is_wall_placement_valid
from game.wall import Wall


class WallPlacementTests(unittest.TestCase):
    def setUp(self):
        self.board = Board()
        self.players = [Player(0, 8, 4), Player(1, 0, 4)]

    def test_opening_wall_is_legal_and_leaves_paths_for_both_players(self):
        wall = Wall("H", 3, 3)
        valid, reason = is_wall_placement_valid(self.board, wall, self.players)

        self.assertTrue(valid, reason)
        self.assertTrue(bfs_path_exists(self.board, self.players[0]))
        self.assertTrue(bfs_path_exists(self.board, self.players[1]))
        self.assertNotIn(wall, self.board.walls)  # validation should not mutate the board

    def test_out_of_bounds_walls_are_rejected(self):
        for wall in (Wall("H", 8, 0), Wall("H", 0, 8),
                     Wall("V", -1, 2), Wall("V", 2, 8)):
            with self.subTest(wall=wall):
                valid, reason = is_wall_placement_valid(self.board, wall, self.players)
                self.assertFalse(valid)
                self.assertEqual(reason, "Out of bounds")

    def test_duplicate_overlapping_and_crossing_walls_are_rejected(self):
        existing = Wall("H", 3, 3)
        self.board.add_wall(existing)

        self.assertFalse(is_wall_placement_valid(
            self.board, Wall("H", 3, 3), self.players)[0])
        self.assertFalse(is_wall_placement_valid(
            self.board, Wall("H", 3, 4), self.players)[0])
        valid, reason = is_wall_placement_valid(
            self.board, Wall("V", 3, 3), self.players)
        self.assertFalse(valid)
        self.assertEqual(reason, "Walls would cross")

    def test_wall_that_closes_last_route_is_rejected_without_mutation(self):
        # four horizontal walls leave only column 8 open
        for col in (0, 2, 4, 6):
            wall = Wall("H", 7, col)
            valid, reason = is_wall_placement_valid(self.board, wall, self.players)
            self.assertTrue(valid, reason)
            self.board.add_wall(wall)

        self.assertTrue(bfs_path_exists(self.board, self.players[0]))
        before_walls = list(self.board.walls)
        before_keys = set(self.board._wall_keys)
        candidate = Wall("V", 7, 7)

        valid, reason = is_wall_placement_valid(self.board, candidate, self.players)
        self.assertFalse(valid)
        self.assertEqual(reason, "Would trap a player")
        self.assertEqual(self.board.walls, before_walls)
        self.assertEqual(self.board._wall_keys, before_keys)

    def test_all_wall_enumerator_only_returns_legal_candidates(self):
        walls = get_valid_walls(self.board, self.players)
        keys = {wall.key() for wall in walls}

        self.assertTrue(walls)
        self.assertEqual(len(keys), len(walls))
        self.assertIn(("H", 3, 3), keys)
        self.assertEqual(self.board.walls, [])


if __name__ == "__main__":
    unittest.main()
