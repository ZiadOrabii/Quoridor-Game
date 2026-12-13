from ui.constants import C_TEXT_MUTED, C_ERROR, C_WIN
from game.board import Board
from game.player import Player
from game.wall import Wall


class Game:
    """
    Manages turns, applies validated actions, detects win conditions.
    Supports PvP and Human-vs-AI game modes.
    Supports undo/redo functionality.
    """

    def __init__(self, game_mode='pvp', ai_difficulty=None):
        self.board   = Board()
        self.players = [
            Player(idx=0, r=8, c=4),
            Player(idx=1, r=0, c=4),
        ]
        self.turn       = 0
        self.winner     = None
        self.message    = ""
        self.msg_color  = C_TEXT_MUTED

        self.game_mode     = game_mode
        self.ai_difficulty = ai_difficulty
        self.ai_turn_start = None
        self.last_ai_search = None

        self._history:    list[dict] = []
        self._redo_stack: list[dict] = []

    def _snapshot(self) -> dict:
        """Capture current game state as a dictionary."""
        return {
            'p0_r': self.players[0].r,
            'p0_c': self.players[0].c,
            'p0_walls': self.players[0].walls_left,
            'p1_r': self.players[1].r,
            'p1_c': self.players[1].c,
            'p1_walls': self.players[1].walls_left,
            'turn': self.turn,
            'winner': self.winner,
            'walls': list(self.board.walls),
            'wall_keys': set(self.board._wall_keys),
        }

    def _restore(self, snap: dict):
        """Restore game state from a snapshot dictionary."""
        self.players[0].r = snap['p0_r']
        self.players[0].c = snap['p0_c']
        self.players[0].walls_left = snap['p0_walls']
        self.players[1].r = snap['p1_r']
        self.players[1].c = snap['p1_c']
        self.players[1].walls_left = snap['p1_walls']
        self.turn = snap['turn']
        self.winner = snap['winner']
        self.board.walls = list(snap['walls'])
        self.board._wall_keys = set(snap['wall_keys'])

    def _save_state(self):
        """Push current state onto history and clear redo stack."""
        self._history.append(self._snapshot())
        self._redo_stack.clear()

    def can_undo(self) -> bool:
        return len(self._history) > 0

    def can_redo(self) -> bool:
        return len(self._redo_stack) > 0

    def undo(self) -> bool:
        """Undo the last action. In AI mode, undoes both AI + player moves."""
        if not self.can_undo():
            self.set_message("Nothing to undo!", C_TEXT_MUTED)
            return False

        self._redo_stack.append(self._snapshot())
        snap = self._history.pop()
        self._restore(snap)

        # in ai mode, undo one extra step so control returns to the human player
        if self.game_mode == 'ai' and self.turn == 1 and self.can_undo():
            self._redo_stack.append(self._snapshot())
            snap = self._history.pop()
            self._restore(snap)

        self.ai_turn_start = None
        self.set_message("Undo!", C_TEXT_MUTED)
        return True

    def redo(self) -> bool:
        """Redo a previously undone action. In AI mode, redoes both player + AI moves."""
        if not self.can_redo():
            self.set_message("Nothing to redo!", C_TEXT_MUTED)
            return False

        self._history.append(self._snapshot())
        snap = self._redo_stack.pop()
        self._restore(snap)

        # in ai mode, redo one extra step so control lands back on the human player
        if self.game_mode == 'ai' and self.turn == 1 and self.can_redo():
            self._history.append(self._snapshot())
            snap = self._redo_stack.pop()
            self._restore(snap)

        self.ai_turn_start = None
        self.set_message("Redo!", C_TEXT_MUTED)
        return True

    @property
    def active(self) -> Player:
        return self.players[self.turn]

    @property
    def opponent(self) -> Player:
        return self.players[1 - self.turn]

    def is_ai_turn(self) -> bool:
        """True when it's the AI's turn to move."""
        return (self.game_mode == 'ai' and
                self.turn == 1 and
                self.winner is None)

    def do_ai_move(self):
        """Execute the AI's best move using minimax."""
        from ai.ai_controller import get_best_move, Mode
        
        if self.ai_difficulty == 'hard':
            mode = Mode.HARD
        elif self.ai_difficulty == 'medium':
            mode = Mode.MEDIUM
        else:
            mode = Mode.EASY
        
        move = get_best_move(self.board, self.players[1], self.players[0], mode)
        from ai.ai_controller import LAST_SEARCH_STATS
        self.last_ai_search = LAST_SEARCH_STATS
        
        if move is None:
            self.set_message("AI has no valid moves!", C_ERROR)
            return
        
        move_type, move_data = move
        
        if move_type == 'move':
            r, c = move_data
            self.move_pawn(r, c)
        elif move_type == 'wall':
            wall = move_data
            self.place_wall(wall)
        else:
            self.set_message(f"Unknown move type: {move_type}", C_ERROR)
        
        self.ai_turn_start = None

    def move_pawn(self, r: int, c: int) -> bool:
        """Try to move active player's pawn to (r,c). Returns True on success."""
        if self.winner is not None:
            return False
        moves = self.board.get_valid_moves(self.active, self.opponent)
        if (r, c) not in moves:
            self.set_message("Invalid move!", C_ERROR)
            return False
        self._save_state()
        self.active.r = r
        self.active.c = c
        self._check_win()
        if self.winner is None:
            self._next_turn()
        return True

    def place_wall(self, wall: Wall) -> bool:
        """Try to place a wall. Returns True on success."""
        if self.winner is not None:
            return False
        if self.active.walls_left == 0:
            self.set_message("No walls remaining!", C_ERROR)
            return False
        
        wall.owner = self.turn
        ok, reason = self.board.is_wall_placement_valid(wall, self.players)
        if not ok:
            self.set_message(f"Invalid wall: {reason}", C_ERROR)
            return False
        
        self._save_state()
        self.board.add_wall(wall)
        self.active.walls_left -= 1
        self._next_turn()
        return True

    def _next_turn(self):
        self.turn = 1 - self.turn
        if self.game_mode == 'ai':
            if self.turn == 1:
                self.set_message("AI is thinking...", C_TEXT_MUTED)
                self.ai_turn_start = None
            else:
                self.set_message("Your turn  –  press M / H / V to switch mode", C_TEXT_MUTED)
        else:
            name = "Player 1" if self.turn == 0 else "Player 2"
            self.set_message(f"{name}'s turn", C_TEXT_MUTED)

    def _check_win(self):
        if self.active.r == self.active.goal_row:
            self.winner = self.active.idx
            if self.game_mode == 'ai':
                if self.winner == 0:
                    self.set_message("You win!", C_WIN)
                else:
                    self.set_message("AI wins!  Better luck next time.", C_WIN)
            else:
                name = "Player 1" if self.winner == 0 else "Player 2"
                self.set_message(f"{name} wins!", C_WIN)

    def set_message(self, text: str, color=C_TEXT_MUTED):
        self.message   = text
        self.msg_color = color

    def reset(self):
        mode = self.game_mode
        diff = self.ai_difficulty
        self.__init__(game_mode=mode, ai_difficulty=diff)

