"""Difficulty policies exposed to the game loop."""

import random

from ai.config import Mode, WEIGHTS, get_config
from ai.search import iterative_deepening, search_fixed_depth
from ai.pathfinding import bfs_distance
from game.rules import get_valid_moves


LAST_SEARCH_STATS = None


def _greedy_move(board, ai, human):
    moves = get_valid_moves(board, ai, human)
    if not moves:
        return None
    ranked = []
    for r, c in moves:
        old = ai.r, ai.c
        ai.r, ai.c = r, c
        ranked.append((bfs_distance(board, ai), random.random(), (r, c)))
        ai.r, ai.c = old
    return ("move", min(ranked)[2])


def get_best_move(board, ai, human, mode):
    global LAST_SEARCH_STATS
    LAST_SEARCH_STATS = None
    if mode == Mode.EASY:
        moves = get_valid_moves(board, ai, human)
        return ("move", random.choice(moves)) if moves else None
    if mode == Mode.MEDIUM:
        config = get_config(mode)
        action, _nodes = search_fixed_depth(board, ai, human, config.depth, config.weights,
                                             alpha_beta=True, include_walls=True)
        return action
    config = get_config(mode)
    action, LAST_SEARCH_STATS = iterative_deepening(
        board, ai, human, config.weights, time_limit=config.time_limit,
        max_depth=config.depth
    )
    return action


def get_greedy_move(board, ai, human):
    """Public baseline used in the strength experiments."""
    return _greedy_move(board, ai, human)
