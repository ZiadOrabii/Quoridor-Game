from ui.constants import GRID
from game.wall import Wall
from game.player import Player
from game.pathfinding import bfs_path_exists


def get_valid_moves(board, mover: Player, other: Player) -> list[tuple[int, int]]:
    """
    Returns list of (r,c) the mover can legally move to this turn.
    Handles straight moves, straight jumps, and diagonal jumps.
    """
    moves = []

    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nr, nc = mover.r + dr, mover.c + dc

        if not board.can_step(mover.r, mover.c, nr, nc):
            continue

        if nr == other.r and nc == other.c:
            # adjacent to opponent so try straight jump first
            jr, jc = nr + dr, nc + dc

            if board.can_step(nr, nc, jr, jc):
                moves.append((jr, jc))
            else:
                # straight jump blocked so allow diagonal steps around opponent
                for ddr, ddc in ((-1, 0), (1, 0), (0, -1), (0, 1)):

                    if ddr == -dr and ddc == -dc:
                        continue  # skip stepping back onto the mover square

                    tr, tc = nr + ddr, nc + ddc

                    if board.can_step(nr, nc, tr, tc):
                        moves.append((tr, tc))
        else:
            moves.append((nr, nc))

    return moves


def is_wall_placement_valid(
    board, wall: Wall, players: list[Player]
) -> tuple[bool, str]:
    """
    Returns (ok, reason).
    Checks: bounds, overlap, crossing, and path-existence for both players.
    """
    o, r, c = wall.orientation, wall.r, wall.c

    # anchor must leave room for a two cell span
    if r < 0 or c < 0:
        return False, "Out of bounds"

    if o == "H" and (r >= GRID - 1 or c >= GRID - 1):
        return False, "Out of bounds"

    if o == "V" and (r >= GRID - 1 or c >= GRID - 1):
        return False, "Out of bounds"

    # shifted walls along the same line overlap part of their span
    if board.has_wall(o, r, c):
        return False, "Wall already there"

    if o == "H":
        if board.has_wall("H", r, c - 1) or board.has_wall("H", r, c + 1):
            return False, "Overlaps existing wall"
        # crossing vertical wall at the same anchor
        if board.has_wall("V", r, c):
            return False, "Walls would cross"

    else:
        if board.has_wall("V", r - 1, c) or board.has_wall("V", r + 1, c):
            return False, "Overlaps existing wall"
        # crossing horizontal wall at the same anchor
        if board.has_wall("H", r, c):
            return False, "Walls would cross"

    # temporarily place wall and check both players still have a path
    board.add_wall(wall)

    try:
        for p in players:
            has_path = bfs_path_exists(board, p)
            if not has_path:
                return False, "Would trap a player"

        return True, ""

    finally:
        # remove the temporary wall explicitly in case of exceptions
        if wall in board.walls:
            board.walls.remove(wall)

        board._wall_keys.discard(wall.key())


def get_valid_walls(board, players: list[Player]) -> list[Wall]:
    """Return every wall placement that passes the complete legality checks."""
    walls = []
    for r in range(GRID - 1):
        for c in range(GRID - 1):
            for orientation in ("H", "V"):
                wall = Wall(orientation, r, c)
                if is_wall_placement_valid(board, wall, players)[0]:
                    walls.append(wall)
    return walls
