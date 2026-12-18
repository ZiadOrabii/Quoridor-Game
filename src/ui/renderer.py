"""A warm tabletop interface for the Quoridor game."""

import pygame
from ui.constants import *
from game.wall import Wall
from game.player import Player
from game.game import Game

INK = (34, 43, 54)
PAPER = (239, 231, 211)
PAPER_DARK = (220, 209, 184)
BOARD_SURFACE = (213, 198, 168)
SQUARE = (234, 224, 201)
SQUARE_ALT = (226, 214, 188)
LINE = (187, 169, 137)
TEAL = (48, 119, 113)
CORAL = (194, 91, 71)
MUTED = (111, 105, 91)
WHITE = (250, 247, 239)


class GameRenderer:
    """Draws the menus, board and status rail without changing game state."""

    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        pygame.font.init()
        self.title = pygame.font.SysFont("Georgia", 48, bold=True)
        self.large = pygame.font.SysFont("Georgia", 25, bold=True)
        self.medium = pygame.font.SysFont("Arial", 18)
        self.small = pygame.font.SysFont("Arial", 14)
        self.tiny = pygame.font.SysFont("Arial", 12)
        self.overlay = pygame.Surface((WIN_W, WIN_H), pygame.SRCALPHA)
        self.btn_reset = pygame.Rect(WIN_W - 222, WIN_H - 52, 184, 38)
        cx = WIN_W // 2
        self.btn_pvp = pygame.Rect(cx - 170, 320, 340, 62)
        self.btn_ai = pygame.Rect(cx - 170, 402, 340, 62)
        self.btn_easy = pygame.Rect(cx - 170, 270, 340, 62)
        self.btn_medium = pygame.Rect(cx - 170, 350, 340, 62)
        self.btn_hard = pygame.Rect(cx - 170, 430, 340, 62)
        self.btn_back = pygame.Rect(cx - 170, 535, 340, 46)

    def _text(self, message, font, color, center):
        surface = font.render(str(message), True, color)
        self.screen.blit(surface, surface.get_rect(center=center))

    def _button(self, rect, label, mouse, accent, hint=""):
        hover = rect.collidepoint(mouse)
        pygame.draw.rect(self.screen, WHITE if hover else PAPER, rect, border_radius=13)
        pygame.draw.rect(self.screen, accent if hover else PAPER_DARK, rect, 2, border_radius=13)
        pygame.draw.circle(self.screen, accent, (rect.x + 27, rect.centery), 7)
        self.screen.blit(self.medium.render(label, True, INK), (rect.x + 48, rect.y + 10))
        if hint:
            self.screen.blit(self.small.render(hint, True, MUTED), (rect.x + 48, rect.y + 35))

    def _menu_background(self):
        self.screen.fill(PAPER)
        # subtle diagonal lines on the menu background
        for i in range(-WIN_H, WIN_W, 52):
            pygame.draw.line(self.screen, (232, 222, 201), (i, 0), (i + WIN_H, WIN_H), 1)
        pygame.draw.rect(self.screen, INK, pygame.Rect(0, 0, WIN_W, 13))

    def draw_menu(self, mouse_pos):
        self._menu_background()
        self._text("QUORIDOR", self.title, INK, (WIN_W // 2, 150))
        self._text("A game of routes, patience, and well-placed walls", self.medium, MUTED,
                   (WIN_W // 2, 211))
        self._text("CHOOSE YOUR TABLE", self.small, TEAL, (WIN_W // 2, 279))
        self._button(self.btn_pvp, "Two players", mouse_pos, TEAL, "Pass the same keyboard")
        self._button(self.btn_ai, "Play the computer", mouse_pos, CORAL, "Choose a playing style next")
        self._text("Local play  ·  9 × 9 board  ·  10 walls each", self.small, MUTED,
                   (WIN_W // 2, WIN_H - 39))

    def draw_difficulty_menu(self, mouse_pos, coming_soon_flash=False):
        self._menu_background()
        self._text("Choose a rival", self.title, INK, (WIN_W // 2, 150))
        self._text("Each level uses a different decision strategy", self.medium, MUTED,
                   (WIN_W // 2, 211))
        self._button(self.btn_easy, "Easy · The Drifter", mouse_pos, TEAL,
                     "Chooses a random legal step")
        self._button(self.btn_medium, "Medium · The Planner", mouse_pos, TEAL,
                     "Looks three turns ahead")
        self._button(self.btn_hard, "Hard · The Cartographer", mouse_pos, CORAL,
                     "Searches until its 2 second budget expires")
        self._button(self.btn_back, "←  Back to table selection", mouse_pos, MUTED)

    def get_menu_button_at(self, pos):
        if self.btn_pvp.collidepoint(pos):
            return "pvp"
        if self.btn_ai.collidepoint(pos):
            return "ai"
        return None

    def get_difficulty_button_at(self, pos):
        for name in ("easy", "medium", "hard", "back"):
            if getattr(self, f"btn_{name}").collidepoint(pos):
                return name
        return None

    @staticmethod
    def cell_rect(r: int, c: int) -> pygame.Rect:
        return pygame.Rect(PAD + c * STEP, PAD + r * STEP, CELL, CELL)

    @staticmethod
    def cell_center(r: int, c: int) -> tuple[int, int]:
        return GameRenderer.cell_rect(r, c).center

    def draw(self, game: Game, ui_state):
        self.screen.fill(PAPER)
        board_rect = pygame.Rect(PAD - 13, PAD - 13, BOARD_PX + 26, BOARD_PX + 26)
        pygame.draw.rect(self.screen, BOARD_SURFACE, board_rect, border_radius=18)
        self._draw_board(game, ui_state)
        self._draw_panel(game, ui_state)
        self._draw_message(game)
        self._draw_reset_button(ui_state)

    def _draw_board(self, game, ui_state):
        hover = ui_state.get("hover_cell")
        self.overlay.fill((0, 0, 0, 0))
        for r in range(GRID):
            for c in range(GRID):
                rect = self.cell_rect(r, c)
                color = SQUARE_ALT if (r + c) % 2 else SQUARE
                if r == 0:
                    color = (206, 222, 211)
                elif r == GRID - 1:
                    color = (235, 211, 194)
                if hover == (r, c):
                    color = (204, 222, 207)
                pygame.draw.rect(self.screen, color, rect, border_radius=7)
                pygame.draw.rect(self.screen, LINE, rect, 1, border_radius=7)
        if ui_state.get("selected_pawn"):
            for r, c in ui_state.get("valid_moves", []):
                cx, cy = self.cell_center(r, c)
                pygame.draw.circle(self.screen, (116, 158, 113), (cx, cy), 8)
                pygame.draw.circle(self.screen, WHITE, (cx, cy), 3)
        for wall in game.board.walls:
            self._draw_wall(wall, self._wall_color(wall.owner))
        wall = ui_state.get("hover_wall")
        if wall:
            self._draw_wall(wall, TEAL if ui_state.get("hover_wall_ok") else CORAL, 155)
        for player in game.players:
            self._draw_pawn(player)

    def _wall_color(self, owner):
        return CORAL if owner == 0 else TEAL

    def _wall_rect(self, wall):
        if wall.orientation == "H":
            return pygame.Rect(PAD + wall.c * STEP, PAD + wall.r * STEP + CELL + 1,
                               2 * CELL + GAP, WALL_THICK + 2)
        return pygame.Rect(PAD + wall.c * STEP + CELL + 1, PAD + wall.r * STEP,
                           WALL_THICK + 2, 2 * CELL + GAP)

    def _draw_wall(self, wall, color, alpha=255):
        rect = self._wall_rect(wall)
        if alpha < 255:
            layer = pygame.Surface(rect.size, pygame.SRCALPHA)
            layer.fill((*color, alpha))
            self.screen.blit(layer, rect.topleft)
        else:
            pygame.draw.rect(self.screen, color, rect, border_radius=4)
            pygame.draw.line(self.screen, (255, 255, 255), rect.topleft,
                             (rect.right - 2, rect.top), 1)

    def _draw_pawn(self, player: Player):
        center = self.cell_center(player.r, player.c)
        color = self._wall_color(player.idx)
        pygame.draw.circle(self.screen, (72, 62, 48), (center[0] + 2, center[1] + 4), 22)
        pygame.draw.circle(self.screen, color, center, 21)
        pygame.draw.circle(self.screen, WHITE, center, 21, 2)
        self._text(str(player.idx + 1), self.medium, WHITE, center)

    def _draw_panel(self, game, ui_state):
        x = PAD + BOARD_PX + 17
        panel = pygame.Rect(x, PAD - 13, WIN_W - x - 25, BOARD_PX + 26)
        pygame.draw.rect(self.screen, INK, panel, border_radius=17)
        self.screen.blit(self.small.render("THE TABLE", True, (194, 197, 184)), (x + 19, PAD + 3))
        names = (["You", f"Computer · {game.ai_difficulty.title()}"] if game.game_mode == "ai"
                 else ["Player One", "Player Two"])
        for idx, player in enumerate(game.players):
            y = PAD + 35 + idx * 145
            active = idx == game.turn and game.winner is None
            accent = self._wall_color(idx)
            pygame.draw.rect(self.screen, (52, 62, 68) if active else (42, 52, 59),
                             pygame.Rect(x + 13, y, panel.width - 26, 119), border_radius=12)
            pygame.draw.circle(self.screen, accent, (x + 35, y + 28), 8)
            self.screen.blit(self.medium.render(names[idx], True, WHITE), (x + 53, y + 15))
            status = "YOUR TURN" if active and not (game.game_mode == "ai" and idx == 1) else ("THINKING" if active else "WAITING")
            self.screen.blit(self.tiny.render(status, True, accent if active else (159, 160, 148)),
                             (x + 23, y + 47))
            self.screen.blit(self.small.render(f"Walls  {player.walls_left} / 10", True, WHITE),
                             (x + 23, y + 74))
            for n in range(10):
                pygame.draw.rect(self.screen, accent if n < player.walls_left else (78, 84, 83),
                                 pygame.Rect(x + 23 + n * 13, y + 99, 8, 10), border_radius=2)

        y = PAD + 345
        mode_name = {"move": "Move pawn", "wall_h": "Lay horizontal wall",
                     "wall_v": "Lay vertical wall"}.get(ui_state.get("mode"), "Move pawn")
        self.screen.blit(self.small.render("ACTION", True, (194, 197, 184)), (x + 19, y))
        self.screen.blit(self.medium.render(mode_name, True, WHITE), (x + 19, y + 23))
        self.screen.blit(self.small.render("M move   H horizontal   V vertical", True, (194, 197, 184)),
                         (x + 19, y + 55))
        self.screen.blit(self.small.render("U undo   Y redo   R restart", True, (194, 197, 184)),
                         (x + 19, y + 79))
        if game.last_ai_search:
            stats = game.last_ai_search
            label = f"Search: depth {stats.completed_depth} · {stats.nodes:,} nodes"
            self.screen.blit(self.tiny.render(label, True, (194, 197, 184)), (x + 19, y + 113))

    def _draw_message(self, game):
        y = PAD + BOARD_PX + 11
        if game.winner == 0:
            color = CORAL
        elif game.winner == 1:
            color = TEAL
        elif game.msg_color == C_ERROR:
            color = CORAL
        else:
            color = INK
        self.screen.blit(self.medium.render(game.message, True, color),
                         pygame.Rect(PAD, y, BOARD_PX, 30))
        if game.winner is not None:
            veil = pygame.Surface((WIN_W, WIN_H), pygame.SRCALPHA)
            veil.fill((28, 35, 38, 125))
            self.screen.blit(veil, (0, 0))
            label = "You win" if game.game_mode == "ai" and game.winner == 0 else (
                "Computer wins" if game.game_mode == "ai" else f"Player {game.winner + 1} wins")
            self._text(label, self.title, WHITE, (WIN_W // 2, WIN_H // 2 - 20))
            self._text("Press R for another game", self.medium, WHITE,
                       (WIN_W // 2, WIN_H // 2 + 33))

    def _draw_reset_button(self, ui_state):
        rect = self.btn_reset
        color = (211, 145, 103) if ui_state.get("btn_reset_hover") else PAPER_DARK
        pygame.draw.rect(self.screen, color, rect, border_radius=10)
        self._text("New game  ·  R", self.small, INK, rect.center)
