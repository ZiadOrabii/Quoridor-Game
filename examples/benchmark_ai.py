"""Run reproducible AI matchups and alpha-beta node-count comparisons.

Examples (from src):
  python ../examples/benchmark_ai.py --pair easy-hard --games 50
  python ../examples/benchmark_ai.py --pair all --games 50 --pruning-positions 20
"""

from __future__ import annotations

import argparse
import csv
import os
import random
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ai import ai_controller
from ai.ai_controller import Mode, WEIGHTS, get_best_move, get_greedy_move
from ai.search import _candidate_walls, search_fixed_depth
from game.game import Game
from game.rules import get_valid_moves

PAIRS = {
    "easy-medium": ("easy", "medium"),
    "easy-hard": ("easy", "hard"),
    "medium-hard": ("medium", "hard"),
    "hard-random": ("hard", "random"),
    "hard-greedy": ("hard", "greedy"),
}


def choose_action(game, policy):
    player, opponent = game.active, game.opponent
    if policy == "greedy":
        return get_greedy_move(game.board, player, opponent)
    mode = {"easy": Mode.EASY, "random": Mode.EASY,
            "medium": Mode.MEDIUM, "hard": Mode.HARD}[policy]
    action = get_best_move(game.board, player, opponent, mode)
    game.last_ai_search = ai_controller.LAST_SEARCH_STATS
    return action


def play_game(policy_a, policy_b, first_seat, seed):
    random.seed(seed)
    game = Game(game_mode="pvp")
    policies = [None, None]
    policies[first_seat] = policy_a
    policies[1 - first_seat] = policy_b
    hard_depths = []
    hard_seconds = []
    turns = 0
    while game.winner is None and turns < 500:
        side = game.turn
        policy = policies[side]
        started = time.perf_counter()
        action = choose_action(game, policy)
        if policy == "hard" and game.last_ai_search is not None:
            hard_depths.append(game.last_ai_search.completed_depth)
            hard_seconds.append(game.last_ai_search.elapsed)
        if action is None:
            break
        kind, payload = action
        valid = (game.move_pawn(*payload) if kind == "move"
                 else game.place_wall(payload))
        if not valid:
            raise RuntimeError(f"{policy} proposed an illegal action: {action}")
        turns += 1
    winner_policy = policies[game.winner] if game.winner is not None else "draw"
    return {
        "winner": winner_policy,
        "winner_seat": game.winner,
        "turns": turns,
        "hard_avg_depth": (sum(hard_depths) / len(hard_depths)) if hard_depths else "",
        "hard_avg_seconds": (sum(hard_seconds) / len(hard_seconds)) if hard_seconds else "",
    }


def run_matchups(args):
    selected = list(PAIRS) if args.pair == "all" else [args.pair]
    raw_path = ROOT / "report" / "benchmark_games.csv"
    summary_path = ROOT / "report" / "benchmark_summary.csv"
    raw_path.parent.mkdir(exist_ok=True)
    raw_rows, summary = [], []
    jobs = []
    for pair_name in selected:
        for game_no in range(args.games):
            first_seat = game_no % 2
            seed = args.seed + len(jobs) * 1009 + game_no
            jobs.append((pair_name, game_no, first_seat, seed))

    completed = []
    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        futures = {
            executor.submit(play_game, *PAIRS[pair_name], first_seat, seed):
                (pair_name, game_no, first_seat)
            for pair_name, game_no, first_seat, seed in jobs
        }
        for future in as_completed(futures):
            pair_name, game_no, first_seat = futures[future]
            result = future.result()
            completed.append((pair_name, game_no, first_seat, result))
            print(f"{pair_name}: game {game_no + 1}/{args.games} — {result['winner']} in {result['turns']} turns")

    for pair_name in selected:
        pair_rows = []
        for row_pair, game_no, first_seat, result in completed:
            if row_pair == pair_name:
                pair_rows.append({"pair": pair_name, "game": game_no + 1,
                                  "first_policy_seat": first_seat, **result})
        raw_rows.extend(sorted(pair_rows, key=lambda row: row["game"]))
    summary = summarize_games(raw_rows, selected)
    for path, rows in ((raw_path, raw_rows), (summary_path, summary)):
        with path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    write_win_chart(summary)
    print(f"Raw games: {raw_path}")
    print(f"Summary:   {summary_path}")


def summarize_games(raw_rows, selected):
    """Summarize wins and calculate Hard metrics over individual Hard turns."""
    summary = []
    for pair_name in selected:
        a, b = PAIRS[pair_name]
        pair_rows = [row for row in raw_rows if row["pair"] == pair_name]
        wins = defaultdict(int)
        hard_moves = 0
        depth_sum = seconds_sum = 0.0
        for row in pair_rows:
            wins[row["winner"]] += 1
            if row["hard_avg_depth"] == "":
                continue
            first_seat = int(row["first_policy_seat"])
            hard_seat = first_seat if a == "hard" else 1 - first_seat
            turns = int(row["turns"])
            moves_in_game = (turns + 1) // 2 if hard_seat == 0 else turns // 2
            hard_moves += moves_in_game
            depth_sum += float(row["hard_avg_depth"]) * moves_in_game
            seconds_sum += float(row["hard_avg_seconds"]) * moves_in_game
        games = len(pair_rows)
        summary.append({
            "pair": pair_name, "games": games, "policy_a": a, "policy_b": b,
            "wins_a": wins[a], "wins_b": wins[b], "draws": wins["draw"],
            "win_rate_a": wins[a] / games if games else 0,
            "hard_moves": hard_moves,
            "hard_avg_depth": depth_sum / hard_moves if hard_moves else "",
            "hard_avg_seconds": seconds_sum / hard_moves if hard_moves else "",
        })
    return summary


def summarize_existing_games():
    raw_path = ROOT / "report" / "benchmark_games.csv"
    with raw_path.open(newline="", encoding="utf-8-sig") as stream:
        raw_rows = list(csv.DictReader(stream))
    selected = [name for name in PAIRS if any(row["pair"] == name for row in raw_rows)]
    summary = summarize_games(raw_rows, selected)
    out = ROOT / "report" / "benchmark_summary.csv"
    with out.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(summary[0]))
        writer.writeheader()
        writer.writerows(summary)
    write_win_chart(summary)
    print(f"Updated summary from {len(raw_rows)} existing games: {out}")


def write_win_chart(rows):
    """Write a dependency-free SVG chart from the actual matchup summary."""
    width, height, bar_h, gap = 760, 80 + 58 * len(rows), 22, 58
    elements = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
                '<rect width="100%" height="100%" fill="#f7f1e4"/>',
                '<text x="24" y="32" font-family="Arial" font-size="20" fill="#222b36">AI matchup win rates</text>']
    for index, row in enumerate(rows):
        y = 61 + index * gap
        rate = float(row["win_rate_a"])
        label = f'{row["policy_a"]} vs {row["policy_b"]}'
        elements.append(f'<text x="24" y="{y + 16}" font-family="Arial" font-size="13" fill="#222b36">{label}</text>')
        elements.append(f'<rect x="185" y="{y}" width="480" height="{bar_h}" rx="5" fill="#ded6c5"/>')
        elements.append(f'<rect x="185" y="{y}" width="{480 * rate:.1f}" height="{bar_h}" rx="5" fill="#307773"/>')
        elements.append(f'<text x="680" y="{y + 16}" font-family="Arial" font-size="13" fill="#222b36">{rate:.1%}</text>')
    elements.append("</svg>")
    chart = ROOT / "report" / "benchmark_win_rates.svg"
    chart.write_text("\n".join(elements), encoding="utf-8")
    print(f"Chart:     {chart}")


def pruning_experiment(count, seed):
    random.seed(seed)
    measurements = []
    seen = set()
    attempts = 0
    while len(measurements) < count:
        attempts += 1
        if attempts > count * 100:
            raise RuntimeError("Could not generate enough unique pruning positions.")
        position = Game(game_mode="pvp")
        for _ in range(random.randint(0, 30)):
            moves = get_valid_moves(position.board, position.active, position.opponent)
            actions = [("move", move) for move in moves]
            if position.active.walls_left:
                walls = _candidate_walls(position.board, position.active, position.opponent)
                actions.extend(("wall", wall) for wall in walls)
            if not actions:
                break
            action, value = random.choice(actions)
            if action == "move":
                position.move_pawn(*value)
            else:
                position.place_wall(value)
            if position.winner is not None:
                position.reset()
        key = (tuple((p.r, p.c, p.walls_left) for p in position.players),
               tuple(sorted(w.key() for w in position.board.walls)), position.turn)
        if key in seen:
            continue
        seen.add(key)
        index = len(measurements)
        board = position.board
        current, other = position.active, position.opponent
        _action, pruned = search_fixed_depth(board, current, other, 3, WEIGHTS,
                                             alpha_beta=True, include_walls=True)
        _action, plain = search_fixed_depth(board, current, other, 3, WEIGHTS,
                                            alpha_beta=False, include_walls=True)
        measurements.append((pruned, plain))
        print(f"Pruning position {index + 1}/{count}: alpha-beta={pruned}, plain={plain}")
    out = ROOT / "report" / "pruning_nodes.csv"
    with out.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(("position", "alpha_beta_nodes", "plain_minimax_nodes"))
        writer.writerows((i + 1, a, b) for i, (a, b) in enumerate(measurements))
        writer.writerow(("average", sum(a for a, _ in measurements) / count,
                         sum(b for _, b in measurements) / count))
    print(f"Pruning data: {out}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pair", choices=[*PAIRS, "all"], default="all")
    parser.add_argument("--games", type=int, default=50)
    parser.add_argument("--seed", type=int, default=472)
    parser.add_argument("--pruning-positions", type=int, default=20)
    parser.add_argument("--workers", type=int, default=min(4, os.cpu_count() or 1))
    parser.add_argument("--skip-pruning", action="store_true")
    parser.add_argument("--pruning-only", action="store_true")
    parser.add_argument("--summarize-only", action="store_true")
    args = parser.parse_args()
    if args.games < 1 or args.pruning_positions < 1 or args.workers < 1:
        parser.error("games, pruning-positions, and workers must be positive")
    if args.summarize_only:
        summarize_existing_games()
        return
    if not args.pruning_only:
        run_matchups(args)
    if args.pruning_only or not args.skip_pruning:
        pruning_experiment(args.pruning_positions, args.seed)


if __name__ == "__main__":
    main()
