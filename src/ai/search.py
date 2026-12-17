"""Turn-limited minimax search for pawn moves and wall placements."""

from __future__ import annotations

import copy
import time
from dataclasses import dataclass

from ai.evaluation import evaluate
from ai.models import EvalWeights
from game.rules import get_valid_moves, is_wall_placement_valid
from game.wall import Wall
from ui.constants import GRID


class SearchExpired(Exception):
    """Raised between nodes when the hard-search budget is exhausted."""


@dataclass
class SearchStats:
    nodes: int = 0
    completed_depth: int = 0
    elapsed: float = 0.0


@dataclass
class SearchContext:
    root_idx: int
    deadline: float | None
    alpha_beta: bool = True
    nodes: int = 0

    def visit(self) -> None:
        self.nodes += 1
        if self.deadline is not None and time.perf_counter() >= self.deadline:
            raise SearchExpired


def _candidate_walls(board, mover, other, context=None):
    """Generate wall slots near either pawn, where a block can matter soon."""
    slots = set()
    for player in (mover, other):
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                r, c = player.r + dr, player.c + dc
                if 0 <= r < GRID - 1 and 0 <= c < GRID - 1:
                    slots.add((r, c, "H"))
                    slots.add((r, c, "V"))
    candidates = []
    ordered_slots = sorted(slots, key=lambda slot: (
        min(abs(slot[0] - mover.r) + abs(slot[1] - mover.c),
            abs(slot[0] - other.r) + abs(slot[1] - other.c)), slot
    ))
    for r, c, orientation in ordered_slots:
        if context is not None and context.deadline is not None and time.perf_counter() >= context.deadline:
            raise SearchExpired
        wall = Wall(orientation, r, c)
        if is_wall_placement_valid(board, wall, (mover, other))[0]:
            candidates.append(wall)
            # cap candidate walls per node to keep branching manageable
            if len(candidates) == 8:
                break
    return candidates


def _actions(board, mover, other, include_walls=True, context=None):
    actions = [("move", pos) for pos in get_valid_moves(board, mover, other)]
    if include_walls and mover.walls_left > 0:
        actions.extend(("wall", wall) for wall in _candidate_walls(board, mover, other, context))
    return actions


def _apply(board, mover, other, action):
    kind, value = action
    if kind == "move":
        old = (mover.r, mover.c)
        mover.r, mover.c = value
        return (kind, old)
    board.add_wall(value)
    mover.walls_left -= 1
    return (kind, value)


def _undo(board, mover, undo):
    kind, value = undo
    if kind == "move":
        mover.r, mover.c = value
    else:
        board.remove_wall(value)
        mover.walls_left += 1


def _ordered_actions(board, mover, other, include_walls, context=None):
    actions = _actions(board, mover, other, include_walls, context)
    # check winning pawn moves first, then pawn progress, then walls
    def rank(action):
        kind, value = action
        if kind == "move":
            return (2 if value[0] == mover.goal_row else 1, -abs(value[0] - mover.goal_row))
        return (0, 0)
    return sorted(actions, key=rank, reverse=True)


def _minimax(board, ai, human, side_idx, depth, alpha, beta, weights,
             context, include_walls=True):
    context.visit()
    if ai.r == ai.goal_row:
        return (1_000_000 + depth) if ai.idx == context.root_idx else (-1_000_000 - depth)
    if human.r == human.goal_row:
        return (1_000_000 + depth) if human.idx == context.root_idx else (-1_000_000 - depth)
    if depth <= 0:
        return evaluate(board, ai, human, weights, use_astar=False)

    maximizing = side_idx == context.root_idx
    mover, other = (ai, human) if side_idx == ai.idx else (human, ai)
    best = float("-inf") if maximizing else float("inf")
    actions = _ordered_actions(board, mover, other, include_walls, context)
    for action in actions:
        undo = _apply(board, mover, other, action)
        value = _minimax(board, ai, human, 1 - side_idx, depth - 1,
                         alpha, beta, weights, context, include_walls)
        _undo(board, mover, undo)
        if maximizing:
            best = max(best, value)
            alpha = max(alpha, best)
        else:
            best = min(best, value)
            beta = min(beta, best)
        if context.alpha_beta and beta <= alpha:
            break
    return best


def search_fixed_depth(board, ai, human, depth, weights, *, alpha_beta=True,
                       include_walls=True):
    """Run one complete search, returning its best action and node count."""
    root = copy.deepcopy(board)
    player_ai, player_human = copy.copy(ai), copy.copy(human)
    context = SearchContext(ai.idx, None, alpha_beta)
    actions = _ordered_actions(root, player_ai, player_human, include_walls, context)
    if not actions:
        return None, 0
    best_action, best_score = actions[0], float("-inf")
    alpha, beta = float("-inf"), float("inf")
    for action in actions:
        undo = _apply(root, player_ai, player_human, action)
        score = _minimax(root, player_ai, player_human, 1 - ai.idx, depth - 1,
                         alpha, beta, weights, context, include_walls)
        _undo(root, player_ai, undo)
        if score > best_score:
            best_action, best_score = action, score
        alpha = max(alpha, best_score)
    return best_action, context.nodes


def iterative_deepening(board, ai, human, weights: EvalWeights,
                        time_limit=2.0, max_depth=32):
    """Return the best action from the deepest fully completed search."""
    started = time.perf_counter()
    # leave a small margin so search exits before the hard time cap
    deadline = started + max(0.01, time_limit - 0.05)
    fallback_moves = get_valid_moves(board, ai, human)
    if fallback_moves:
        best_action = ("move", fallback_moves[0])
    elif ai.walls_left:
        walls = _actions(board, ai, human, True)
        best_action = walls[0] if walls else None
    else:
        best_action = None

    stats = SearchStats()
    root = copy.deepcopy(board)
    player_ai, player_human = copy.copy(ai), copy.copy(human)
    for depth in range(1, max_depth + 1):
        context = SearchContext(ai.idx, deadline, True)
        try:
            actions = _ordered_actions(root, player_ai, player_human, True, context)
            depth_best, depth_score = best_action, float("-inf")
            alpha, beta = float("-inf"), float("inf")
            for action in actions:
                context.visit()
                undo = _apply(root, player_ai, player_human, action)
                try:
                    score = _minimax(root, player_ai, player_human, 1 - ai.idx,
                                     depth - 1, alpha, beta, weights, context)
                finally:
                    _undo(root, player_ai, undo)
                if score > depth_score:
                    depth_best, depth_score = action, score
                alpha = max(alpha, depth_score)
            if depth_best is not None:
                best_action = depth_best
                stats.completed_depth = depth
            stats.nodes += context.nodes
        except SearchExpired:
            stats.nodes += context.nodes
            break
    stats.elapsed = time.perf_counter() - started
    return best_action, stats
