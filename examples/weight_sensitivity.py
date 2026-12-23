"""Find and print a real position where heuristic weights change a decision."""

import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ai.ai_controller import WEIGHTS
from ai.models import EvalWeights
from ai.search import search_fixed_depth
from game.game import Game
from game.rules import get_valid_moves
from game.wall import Wall


def action_text(action):
    kind, value = action
    if kind == "move":
        return f"move to {value}"
    return f"place {value.orientation} wall at ({value.r}, {value.c})"


def main():
    random.seed(472)
    distance_first = WEIGHTS
    wall_first = EvalWeights(distance=3, walls=30, mobility=2)
    for trial in range(1, 151):
        game = Game(game_mode="pvp")
        # walk random legal pawn steps to reach a varied position
        for _ in range(random.randint(4, 35)):
            moves = get_valid_moves(game.board, game.active, game.opponent)
            if not moves:
                break
            game.move_pawn(*random.choice(moves))
            if game.winner is not None:
                game.reset()
        ai, opponent = game.active, game.opponent
        first, _ = search_fixed_depth(game.board, ai, opponent, 1, distance_first,
                                      alpha_beta=True, include_walls=True)
        second, _ = search_fixed_depth(game.board, ai, opponent, 1, wall_first,
                                       alpha_beta=True, include_walls=True)
        if first != second:
            print(f"Seed: 472; sampled position: {trial}")
            print(f"AI pawn: ({ai.r},{ai.c}), walls left: {ai.walls_left}")
            print(f"Opponent pawn: ({opponent.r},{opponent.c}), walls left: {opponent.walls_left}")
            print("Placed walls:", "; ".join(
                f"{w.orientation}@{w.r},{w.c}" for w in game.board.walls) or "none")
            print(f"Weights {distance_first}: {action_text(first)}")
            print(f"Weights {wall_first}: {action_text(second)}")
            return
    raise SystemExit("No differing decision found; increase the sample count or vary weights.")


if __name__ == "__main__":
    main()
