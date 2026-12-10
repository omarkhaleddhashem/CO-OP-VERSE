# ==========================================
# FIGHTSCREEN.PY
# The actual game: two stickmen fight in rounds.
# First to win 2 rounds wins the match.
#
# The screen goes through these phases:
#   "intro"      - shows "ROUND 1" then "FIGHT!"  (players can't move yet)
#   "fighting"   - players fight
#   "round_over" - someone is K.O., short pause, then next round
#   "match_over" - winner text, ENTER = rematch, ESC = menu
# ==========================================

import pygame
from OpenGL.GLUT import GLUT_BITMAP_HELVETICA_18, GLUT_BITMAP_TIMES_ROMAN_24

from GameComponents.Drawing import draw_rect, draw_rect_outline, draw_circle, draw_text, \
    draw_text_centered, draw_big_text_centered, draw_textured_rect
from GameComponents.Stickman import Stickman, MAX_HEALTH, HIP_Y
from GameComponents.Controls import PLAYER1_KEYS, PLAYER2_KEYS
from GameComponents.Language import text

ROUNDS_TO_WIN = 2
INTRO_FRAMES = 120
ROUND_OVER_FRAMES = 150
BAR_WIDTH = 300


class FightScreen:

    def __init__(self, settings, background):
        self.settings = settings
        self.background = background
        self.player1 = Stickman(200, 1, (1, 1, 1), "none", PLAYER1_KEYS)
        self.player2 = Stickman(600, -1, (1, 1, 1), "none", PLAYER2_KEYS)
        self.new_match()

    # ======================================
    # MATCH / ROUND SETUP
    # ======================================

    def new_match(self):
        # Take the colours and looks chosen in Settings
        self.player1.color = self.settings.player_color(1)
        self.player1.accessory = self.settings.player_accessory(1)
        self.player2.color = self.settings.player_color(2)
        self.player2.accessory = self.settings.player_accessory(2)
        self.wins = [0, 0]
        self.round_number = 1
        self.start_round()

    def start_round(self):
        self.player1.reset()
        self.player2.reset()
        self.phase = "intro"
        self.timer = 0
        self.sparks = []            # hit effects: [x, y, frames left]
        self.round_winner = None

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
        keys = pygame.key.get_pressed()

        # Players can only use the keyboard while fighting
        if self.phase != "fighting":
            keys = None

        damage1 = self.player1.update(keys, self.player2)
        damage2 = self.player2.update(keys, self.player1)
        if damage1:
            self.add_spark(self.player2)
        if damage2:
            self.add_spark(self.player1)

        # Hit sparks fade away
        for spark in self.sparks:
            spark[2] -= 1
        self.sparks = [s for s in self.sparks if s[2] > 0]

        # Change phase
        if self.phase == "intro" and self.timer >= INTRO_FRAMES:
            self.phase = "fighting"

        elif self.phase == "fighting":
            if self.player1.is_knocked_out() or self.player2.is_knocked_out():
                self.round_winner = 1 if self.player2.is_knocked_out() else 2
                self.wins[self.round_winner - 1] += 1
                self.phase = "round_over"
                self.timer = 0

        elif self.phase == "round_over" and self.timer >= ROUND_OVER_FRAMES:
            if max(self.wins) >= ROUNDS_TO_WIN:
                self.phase = "match_over"
            else:
                self.round_number += 1
                self.start_round()
        return None

    def add_spark(self, target):
        self.sparks.append([target.x, target.y + HIP_Y + 25, 10])

    # ======================================
    # DRAW
    # ======================================

    def draw_health_bar(self, x, player, number, wins, align_right):
        name = text(self.settings, "player1" if number == 1 else "player2")
        health_part = player.health / MAX_HEALTH
        draw_rect(x, 540, BAR_WIDTH, 22, (0.3, 0.05, 0.05))                # empty bar
        if align_right:   # player 2's bar empties towards the right side
            draw_rect(x + BAR_WIDTH * (1 - health_part), 540, BAR_WIDTH * health_part, 22, player.color)
        else:
            draw_rect(x, 540, BAR_WIDTH * health_part, 22, player.color)
        draw_rect_outline(x, 540, BAR_WIDTH, 22, (1, 1, 1))
        draw_text(x if not align_right else x + BAR_WIDTH - 95, 570, name, (1, 1, 1))

        # One circle per round won, under the bar
        for i in range(ROUNDS_TO_WIN):
            cx = x + 10 + i * 22 if not align_right else x + BAR_WIDTH - 10 - i * 22
            draw_circle(cx, 525, 7, (1, 1, 1))
            draw_circle(cx, 525, 5, (1, 0.8, 0.2) if i < wins else (0.2, 0.2, 0.2))

    def draw(self):
        draw_textured_rect(self.background, 0, 0, 800, 600)

        self.player1.draw()
        self.player2.draw()

        for x, y, life in self.sparks:
            draw_circle(x, y, 4 + (10 - life) * 2, (1, 1, 0.6), filled=False)
            draw_circle(x, y, life * 0.8, (1, 0.9, 0.3))

        self.draw_health_bar(30, self.player1, 1, self.wins[0], False)
        self.draw_health_bar(470, self.player2, 2, self.wins[1], True)
        draw_text_centered(400, 575, f"{text(self.settings, 'round')} {self.round_number}",
                           (1, 0.8, 0.2), GLUT_BITMAP_TIMES_ROMAN_24)
        draw_text(10, 10, text(self.settings, "pause_hint"), (0.9, 0.9, 0.9))

        # Big messages in the middle
        yellow = (1, 0.8, 0.2)
        if self.phase == "intro":
            if self.timer < INTRO_FRAMES * 0.6:
                draw_big_text_centered(400, 330, f"{text(self.settings, 'round')} {self.round_number}", yellow, 0.45, 5)
            else:
                draw_big_text_centered(400, 330, text(self.settings, "fight"), (1, 0.3, 0.2), 0.55, 6)

        elif self.phase == "round_over":
            draw_big_text_centered(400, 340, text(self.settings, "ko"), (1, 0.3, 0.2), 0.6, 6)
            name = text(self.settings, f"player{self.round_winner}")
            draw_text_centered(400, 300, f"{name} {text(self.settings, 'wins_round')}", (1, 1, 1),
                               GLUT_BITMAP_TIMES_ROMAN_24)

        elif self.phase == "match_over":
            winner = 1 if self.wins[0] > self.wins[1] else 2
            draw_rect(150, 250, 500, 170, (0.08, 0.08, 0.12))
            draw_rect_outline(150, 250, 500, 170, yellow, 3)
            draw_big_text_centered(400, 360, text(self.settings, f"player{winner}"),
                                   self.settings.player_color(winner), 0.35, 5)
            draw_text_centered(400, 320, text(self.settings, "wins_match"), yellow, GLUT_BITMAP_TIMES_ROMAN_24)
            draw_text_centered(400, 275, text(self.settings, "end_hint"), (1, 1, 1))
