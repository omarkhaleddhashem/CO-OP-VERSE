# ==========================================
# MATCHSCREEN.PY
# The actual game: two mallets, one puck, first to 5 goals wins.
#
# The screen goes through these phases:
#   "intro"      - shows "GET READY" then "GO!"   (mallets can't move yet)
#   "playing"    - players play
#   "goal"       - someone scored, short pause, then the puck is served again
#   "match_over" - winner text, ENTER = rematch, ESC = menu
# ==========================================

import pygame
from OpenGL.GLUT import GLUT_BITMAP_HELVETICA_18, GLUT_BITMAP_TIMES_ROMAN_24

from GameComponents.Drawing import draw_rect, draw_rect_outline, draw_text, draw_text_right, \
    draw_text_centered, draw_big_text_centered
from GameComponents.Mallet import Mallet
from GameComponents.Puck import Puck
from GameComponents.Physics import mallet_hits_puck
from GameComponents.Controls import PLAYER1_KEYS, PLAYER2_KEYS
from GameComponents import Table
from GameComponents.Language import text

GOALS_TO_WIN = 5
INTRO_FRAMES = 120
GOAL_FRAMES = 120
SERVE_OFFSET = 120        # after a goal, the puck starts this far into the loser's half
YELLOW = (1, 0.85, 0.3)


class MatchScreen:

    def __init__(self, settings, table_texture, music):
        self.settings = settings
        self.table_texture = table_texture
        self.music = music
        self.mallet1 = Mallet(1, (1, 1, 1), "classic", PLAYER1_KEYS)
        self.mallet2 = Mallet(2, (1, 1, 1), "classic", PLAYER2_KEYS)
        self.puck = Puck()
        self.new_match()

    # ======================================
    # MATCH SETUP
    # ======================================

    def new_match(self):
        # Take the colours and looks chosen in Settings
        for number, mallet in ((1, self.mallet1), (2, self.mallet2)):
            mallet.color = self.settings.player_color(number)
            mallet.style = self.settings.player_style(number)
        self.score = [0, 0]
        self.scorer = None              # who scored the last goal
        self.serve(Table.CENTER_X)
        self.phase = "intro"
        self.timer = 0

    def serve(self, puck_x):
        # Mallets back in front of their goals, puck still at puck_x
        self.mallet1.reset()
        self.mallet2.reset()
        self.puck.reset(puck_x)

    # ======================================
    # INPUT
    # ======================================

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return "MENU"
            if event.key == pygame.K_RETURN and self.phase == "match_over":
                self.new_match()
        return None

    # ======================================
    # UPDATE
    # ======================================

    def update(self):
        self.timer += 1

        if self.phase == "intro":
            self.mallet1.update(None)
            self.mallet2.update(None)
            if self.timer >= INTRO_FRAMES:
                self.phase = "playing"

        elif self.phase == "playing":
            self.play_frame()

        elif self.phase == "goal" and self.timer >= GOAL_FRAMES:
            if max(self.score) >= GOALS_TO_WIN:
                self.phase = "match_over"
            else:
                # The player who was scored on gets the puck in their half
                side = -1 if self.scorer == 2 else 1
                self.serve(Table.CENTER_X + side * SERVE_OFFSET)
                self.phase = "playing"
        return None

    def play_frame(self):
        # 1. Move the mallets with the keyboard
        keys = pygame.key.get_pressed()
        self.mallet1.update(keys)
        self.mallet2.update(keys)

        # 2. Mallet hits puck?
        for mallet in (self.mallet1, self.mallet2):
            if mallet_hits_puck(mallet, self.puck):
                self.music.effect("hit")

        # 3. Move the puck, bounce on walls, check for a goal
        result = self.puck.update()
        if result == "wall":
            self.music.effect("hit")
        elif result in (1, 2):
            self.scorer = result
            self.score[result - 1] += 1
            self.music.effect("goal")
            self.phase = "goal"
            self.timer = 0

    # ======================================
    # DRAW
    # ======================================

    def draw_scoreboard(self):
        draw_rect(0, 500, 800, 100, (0.06, 0.06, 0.12))
        for number, x in ((1, 60), (2, 740)):
            color = self.settings.player_color(number)
            name = text(self.settings, f"player{number}")
            if number == 1:
                draw_text(x, 560, name, color, GLUT_BITMAP_TIMES_ROMAN_24)
            else:
                draw_text_right(x, 560, name, color, GLUT_BITMAP_TIMES_ROMAN_24)
            # one small dot per goal needed, filled in when scored
            for i in range(GOALS_TO_WIN):
                cx = x + 8 + i * 22 if number == 1 else x - 8 - i * 22
                filled = i < self.score[number - 1]
                draw_rect(cx - 7, 525, 14, 14, color if filled else (0.25, 0.25, 0.3))

        # Big score in the middle:  2 - 1
        draw_big_text_centered(400, 535, f"{self.score[0]}  -  {self.score[1]}", (1, 1, 1), 0.38, 5)
        draw_text_centered(400, 507, text(self.settings, "pause_hint"), (0.6, 0.6, 0.7))

    def draw(self):
        flash = 0
        if self.phase == "goal" and self.timer % 20 < 10:
            flash = 1 if self.scorer == 2 else 2              # the goal the puck went into
        flash_color = self.settings.player_color(self.scorer) if self.scorer else (1, 1, 1)

        Table.draw_table(self.table_texture, flash, flash_color)
        self.puck.draw()
        self.mallet1.draw()
        self.mallet2.draw()
        self.draw_scoreboard()

        # Big messages in the middle of the table, on a dark see-through band
        if self.phase in ("intro", "goal"):
            draw_rect(Table.LEFT, 285, Table.RIGHT - Table.LEFT, 100, (0, 0, 0), alpha=0.55)

        if self.phase == "intro":
            if self.timer < INTRO_FRAMES * 0.6:
                draw_big_text_centered(400, 315, text(self.settings, "get_ready"), YELLOW, 0.4, 5)
            else:
                draw_big_text_centered(400, 310, text(self.settings, "go"), (0.3, 1.0, 0.4), 0.55, 6)

        elif self.phase == "goal":
            color = self.settings.player_color(self.scorer)
            draw_big_text_centered(400, 325, text(self.settings, "goal"), color, 0.4, 6)
            name = text(self.settings, f"player{self.scorer}")
            draw_text_centered(400, 297, f"{name} {text(self.settings, 'scores')}", (1, 1, 1),
                               GLUT_BITMAP_TIMES_ROMAN_24)

        elif self.phase == "match_over":
            winner = 1 if self.score[0] > self.score[1] else 2
            draw_rect(150, 180, 500, 170, (0.06, 0.06, 0.12))
            draw_rect_outline(150, 180, 500, 170, YELLOW, 3)
            draw_big_text_centered(400, 290, text(self.settings, f"player{winner}"),
                                   self.settings.player_color(winner), 0.35, 5)
            draw_text_centered(400, 250, text(self.settings, "wins_match"), YELLOW, GLUT_BITMAP_TIMES_ROMAN_24)
            draw_text_centered(400, 205, text(self.settings, "end_hint"), (1, 1, 1))
