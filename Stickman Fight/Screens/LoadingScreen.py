# ==========================================
# LOADINGSCREEN.PY
# The first screen: the title, two stickmen trading punches,
# and a loading bar. After about 3 seconds it opens the menu.
# ==========================================

import pygame
from OpenGL.GLUT import GLUT_BITMAP_HELVETICA_18

from GameComponents.Drawing import draw_rect, draw_rect_outline, draw_text_centered, \
    draw_big_text_centered, draw_line
from GameComponents.Stickman import Stickman, GROUND_Y
from GameComponents.Language import text

LOADING_FRAMES = 180      # 180 frames / 60 fps = 3 seconds


class LoadingScreen:

    def __init__(self, settings):
        self.settings = settings
        self.frame = 0
        # Two stickmen in the middle, looking at each other
        self.fighter1 = Stickman(330, 1, settings.player_color(1), settings.player_accessory(1))
        self.fighter2 = Stickman(470, -1, settings.player_color(2), settings.player_accessory(2))
        for fighter in (self.fighter1, self.fighter2):
            fighter.ground_y = GROUND_Y + 150     # stand on the platform, not the floor
            fighter.reset()

    def handle_event(self, event):
        return None              # nothing to press while loading

    def update(self):
        self.frame += 1

        # Take turns: every 40 frames one of them punches or kicks
        if self.frame % 40 == 0:
            attacker = self.fighter1 if (self.frame // 40) % 2 == 0 else self.fighter2
            attacker.start_attack("kick" if self.frame % 120 == 0 else "punch")

        # Update with no keyboard (keys=None) and no opponent, so nobody gets hurt
        self.fighter1.update(None, None)
        self.fighter2.update(None, None)

        if self.frame >= LOADING_FRAMES:
            return "MENU"
        return None

    def draw(self):
        draw_rect(0, 0, 800, 600, (0.08, 0.08, 0.12))
        draw_big_text_centered(400, 440, text(self.settings, "title"), (1, 0.8, 0.2), 0.42, 5)

        # A small platform under the fighters
        draw_line(220, GROUND_Y + 150, 580, GROUND_Y + 150, (0.5, 0.5, 0.6), 4)
        self.fighter1.draw()
        self.fighter2.draw()

        # Loading bar fills up from left to right
        progress = min(1, self.frame / LOADING_FRAMES)
        draw_rect_outline(200, 120, 400, 24, (1, 1, 1))
        draw_rect(203, 123, 394 * progress, 18, (1, 0.8, 0.2))
        draw_text_centered(400, 90, text(self.settings, "loading") + f"  {int(progress * 100)}%",
                           (0.8, 0.8, 0.8), GLUT_BITMAP_HELVETICA_18)
