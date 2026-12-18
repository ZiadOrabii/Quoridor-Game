import unittest

from game.game import Game
from game.wall import Wall


class GameFlowTests(unittest.TestCase):
    def test_initial_state_and_turn_switch_after_move(self):
        game = Game()

        self.assertEqual((game.players[0].r, game.players[0].c), (8, 4))
        self.assertEqual((game.players[1].r, game.players[1].c), (0, 4))
        self.assertEqual([player.walls_left for player in game.players], [10, 10])
        self.assertTrue(game.move_pawn(7, 4))
        self.assertEqual(game.turn, 1)
        self.assertEqual((game.players[0].r, game.players[0].c), (7, 4))

    def test_invalid_move_does_not_change_the_position_or_turn(self):
        game = Game()

        self.assertFalse(game.move_pawn(8, 8))
        self.assertEqual((game.players[0].r, game.players[0].c), (8, 4))
        self.assertEqual(game.turn, 0)
        self.assertFalse(game.can_undo())

    def test_wall_spend_and_turn_switch(self):
        game = Game()

        self.assertTrue(game.place_wall(Wall("H", 3, 3)))
        self.assertEqual(game.players[0].walls_left, 9)
        self.assertEqual(len(game.board.walls), 1)
        self.assertEqual(game.turn, 1)

    def test_win_is_detected_on_the_goal_row(self):
        game = Game()
        game.players[0].r, game.players[0].c = 1, 4
        game.players[1].r, game.players[1].c = 0, 8

        self.assertTrue(game.move_pawn(0, 4))
        self.assertEqual(game.winner, 0)
        self.assertIn("wins", game.message)

    def test_undo_and_redo_restore_a_pawn_move(self):
        game = Game()
        self.assertTrue(game.move_pawn(7, 4))

        self.assertTrue(game.undo())
        self.assertEqual((game.players[0].r, game.players[0].c), (8, 4))
        self.assertEqual(game.turn, 0)
        self.assertTrue(game.redo())
        self.assertEqual((game.players[0].r, game.players[0].c), (7, 4))
        self.assertEqual(game.turn, 1)

    def test_human_vs_easy_ai_completes_the_computer_turn(self):
        game = Game(game_mode="ai", ai_difficulty="easy")
        self.assertTrue(game.move_pawn(7, 4))
        self.assertTrue(game.is_ai_turn())

        game.do_ai_move()

        self.assertFalse(game.is_ai_turn())
        self.assertEqual(game.turn, 0)
        self.assertEqual(game.players[1].walls_left +
                         sum(w.owner == 1 for w in game.board.walls), 10)

    def test_reset_restores_new_game_state_and_keeps_mode(self):
        game = Game(game_mode="ai", ai_difficulty="medium")
        game.move_pawn(7, 4)
        game.reset()

        self.assertEqual(game.game_mode, "ai")
        self.assertEqual(game.ai_difficulty, "medium")
        self.assertEqual(game.turn, 0)
        self.assertIsNone(game.winner)
        self.assertEqual(game.board.walls, [])
        self.assertEqual((game.players[0].r, game.players[0].c), (8, 4))


if __name__ == "__main__":
    unittest.main()
