# ==========================================
# HOWTOPLAYSCREEN.PY
# Shows each player's keys (read from Controls.py) and the rules.
# ==========================================

import pygame
from OpenGL.GLUT import GLUT_BITMAP_HELVETICA_18, GLUT_BITMAP_TIMES_ROMAN_24

from GameComponents.Drawing import draw_rect, draw_rect_outline, draw_text, draw_text_centered, \
    draw_big_text_centered, draw_textured_rect
from GameComponents.Controls import PLAYER1_KEY_NAMES, PLAYER2_KEY_NAMES
from GameComponents.Language import text

ACTIONS = ["left", "right", "jump", "block", "punch", "kick"]


class HowToPlayScreen:

    def __init__(self, settings, background):
        self.settings = settings
        self.background = background

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_RETURN):
            return "MENU"
        if event.type == pygame.MOUSEBUTTONDOWN:
            return "MENU"
        return None

    def update(self):
        return None

    def draw_player_box(self, x, title_key, key_names, color):
        draw_rect(x, 150, 330, 300, (0.1, 0.1, 0.15))
        draw_rect_outline(x, 150, 330, 300, color)
        draw_text_centered(x + 165, 415, text(self.settings, title_key), color,
                           GLUT_BITMAP_TIMES_ROMAN_24)
        for i, action in enumerate(ACTIONS):
            y = 370 - i * 38
            draw_text(x + 20, y, text(self.settings, action), (0.9, 0.9, 0.9))
            draw_text(x + 200, y, key_names[action], (1, 0.8, 0.2))

    def draw(self):
        draw_textured_rect(self.background, 0, 0, 800, 600, brightness=0.35)
        draw_big_text_centered(400, 510, text(self.settings, "how_to_play").upper(),
                               (1, 0.8, 0.2), 0.3, 4)

        self.draw_player_box(50, "player1", PLAYER1_KEY_NAMES, self.settings.player_color(1))
        self.draw_player_box(420, "player2", PLAYER2_KEY_NAMES, self.settings.player_color(2))

        draw_text_centered(400, 110, text(self.settings, "rule1"), (1, 1, 1), GLUT_BITMAP_HELVETICA_18)
        draw_text_centered(400, 80, text(self.settings, "rule2"), (1, 1, 1), GLUT_BITMAP_HELVETICA_18)
        draw_text_centered(400, 25, text(self.settings, "back_hint"), (0.8, 0.8, 0.8))
