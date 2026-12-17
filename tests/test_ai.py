import copy
import time
import unittest

from ai import ai_controller
from ai.ai_controller import Mode, get_best_move, get_greedy_move
from ai.pathfinding import bfs_distance
from game.board import Board
from game.player import Player
from game.rules import get_valid_moves, is_wall_placement_valid


def assert_legal_action(test_case, board, ai, opponent, action):
    test_case.assertIsNotNone(action)
    kind, value = action
    if kind == "move":
        test_case.assertIn(value, get_valid_moves(board, ai, opponent))
    else:
        test_case.assertEqual(kind, "wall")
        test_case.assertGreater(ai.walls_left, 0)
        test_case.assertTrue(is_wall_placement_valid(board, value, [ai, opponent])[0])


class AIActionLegalityTests(unittest.TestCase):
    def setUp(self):
        self.board = Board()
        self.ai = Player(1, 0, 4)
        self.opponent = Player(0, 8, 4)

    def test_easy_returns_a_random_legal_pawn_move(self):
        action = get_best_move(self.board, self.ai, self.opponent, Mode.EASY)

        self.assertEqual(action[0], "move")
        assert_legal_action(self, self.board, self.ai, self.opponent, action)

    def test_greedy_chooses_a_shortest_path_step(self):
        action = get_greedy_move(self.board, self.ai, self.opponent)
        legal = get_valid_moves(self.board, self.ai, self.opponent)
        distances = []
        for destination in legal:
            moved = copy.copy(self.ai)
            moved.r, moved.c = destination
            distances.append(bfs_distance(self.board, moved))

        self.assertEqual(action[0], "move")
        self.assertIn(action[1], legal)
        selected = copy.copy(self.ai)
        selected.r, selected.c = action[1]
        self.assertEqual(bfs_distance(self.board, selected), min(distances))

    def test_medium_returns_a_legal_depth_three_action(self):
        action = get_best_move(self.board, self.ai, self.opponent, Mode.MEDIUM)

        assert_legal_action(self, self.board, self.ai, self.opponent, action)

    def test_hard_returns_a_legal_action_within_its_time_budget(self):
        started = time.perf_counter()
        action = get_best_move(self.board, self.ai, self.opponent, Mode.HARD)
        elapsed = time.perf_counter() - started

        assert_legal_action(self, self.board, self.ai, self.opponent, action)
        self.assertIsNotNone(ai_controller.LAST_SEARCH_STATS)
        self.assertGreaterEqual(ai_controller.LAST_SEARCH_STATS.completed_depth, 1)
        self.assertLessEqual(elapsed, 2.0)
        self.assertLessEqual(ai_controller.LAST_SEARCH_STATS.elapsed, 2.0)


if __name__ == "__main__":
    unittest.main()
