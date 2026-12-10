
# ==========================================
# HOWTOPLAYPANEL.PY
# Screen that explains the controls and the goal.
#
# Each key is drawn as a small "key cap" box. The arrow keys
# show a triangle (GL_TRIANGLES) pointing in their direction.
# Same panel and button style as Settings (UI.py).
#
# ==========================================

import pygame
from OpenGL.GL import *

from GameComponents.UI import (
    UIDrawer, ORANGE,
    TEXT_ORANGE, TEXT_WHITE, TEXT_GREY, TEXT_BLUE, TEXT_RED
)


BLUE = (0.35, 0.60, 1.00)
RED = (1.00, 0.35, 0.30)


class HowToPlayPanel:

    def __init__(self, screen_width=1280, screen_height=720):

        self.screen_width = screen_width
        self.screen_height = screen_height

        self.ui = UIDrawer()

        # Panel position and size
        self.panel_x = 190
        self.panel_y = 80
        self.panel_width = 900
        self.panel_height = 570

        # Back button (x, y, width, height)
        self.back_button = (540, 100, 200, 56)

        self.key_size = 54


    # ======================================
    # DRAW ONE KEY CAP
    # (x, y) = bottom-left corner.  label = text on the key,
    # or "UP"/"DOWN"/"LEFT"/"RIGHT" to draw an arrow instead.
    # ======================================

    def draw_key(self, x, y, label, color, width=None):

        if width is None:
            width = self.key_size

        h = self.key_size

        # Key body, a darker "side" under it to look pressed-in 3D
        self.ui.draw_rectangle(x, y - 5, width, h, (0.03, 0.03, 0.04), 0.9)
        self.ui.draw_rectangle(x, y, width, h, (0.16, 0.17, 0.20))
        self.ui.draw_outline(x, y, width, h, color, 2)

        cx = x + width / 2
        cy = y + h / 2
        s = 12   # arrow size

        arrows = {
            "UP":    [(cx - s, cy - s / 2), (cx + s, cy - s / 2), (cx, cy + s)],
            "DOWN":  [(cx - s, cy + s / 2), (cx + s, cy + s / 2), (cx, cy - s)],
            "LEFT":  [(cx + s / 2, cy - s), (cx + s / 2, cy + s), (cx - s, cy)],
            "RIGHT": [(cx - s / 2, cy - s), (cx - s / 2, cy + s), (cx + s, cy)],
        }

        if label in arrows:

            glColor3f(1, 1, 1)
            glBegin(GL_TRIANGLES)
            for px, py in arrows[label]:
                glVertex2f(px, py)
            glEnd()

        else:
            self.ui.draw_text(label, cx, cy, 22, TEXT_WHITE,
                              align="center", valign="center")


    # ======================================
    # DRAW ONE PLAYER COLUMN
    # keys = (forward, left, backward, right, fire, fire_width)
    # ======================================

    def draw_player(self, center_x, name, text_color, color, keys, help_lines):

        k = self.key_size
        gap = 8

        forward, left, backward, right, fire, fire_width = keys

        # Player name
        self.ui.draw_text(name, center_x, 540, 30, text_color,
                          align="center", valign="center")

        # Keyboard-like layout:   [F]
        #                      [L][B][R]
        #                      [  FIRE  ]
        top_y = 450
        row_y = top_y - k - gap
        fire_y = row_y - k - gap - 4

        self.draw_key(center_x - k / 2, top_y, forward, color)

        self.draw_key(center_x - k * 1.5 - gap, row_y, left, color)
        self.draw_key(center_x - k / 2, row_y, backward, color)
        self.draw_key(center_x + k / 2 + gap, row_y, right, color)

        self.draw_key(center_x - fire_width / 2, fire_y, fire, color, fire_width)

        # What each key does
        line_y = fire_y - 32

        for line in help_lines:
            self.ui.draw_text(line, center_x, line_y, 18, TEXT_GREY,
                              align="center", valign="center")
            line_y -= 24


    # ======================================
    # DRAW THE WHOLE PANEL
    # ======================================

    def draw(self):

        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        mouse_x, mouse_y = pygame.mouse.get_pos()
        mouse_y = self.screen_height - mouse_y

        center_x = self.panel_x + self.panel_width / 2

        self.ui.draw_panel(
            self.panel_x, self.panel_y,
            self.panel_width, self.panel_height
        )

        # Title
        self.ui.draw_text("HOW TO PLAY", center_x, 605, 42, TEXT_ORANGE,
                          align="center", valign="center")

        # Thin divider between the two players
        self.ui.draw_rectangle(center_x - 1, 235, 2, 330, ORANGE, 0.5)

        # Player 1 (left) and Player 2 (right)
        self.draw_player(
            center_x - 220, "PLAYER 1", TEXT_BLUE, BLUE,
            ("W", "A", "S", "D", "SPACE", 200),
            ["W / S :  FORWARD / BACK", "A / D :  TURN", "SPACE :  FIRE"]
        )

        self.draw_player(
            center_x + 220, "PLAYER 2", TEXT_RED, RED,
            ("UP", "LEFT", "DOWN", "RIGHT", "ENTER", 140),
            ["ARROWS :  MOVE / TURN", "ENTER :  FIRE", ""]
        )

        # Goal
        self.ui.draw_text("DESTROY THE ENEMY TANK  -  5 HITS WINS THE ROUND",
                          center_x, 198, 22, TEXT_WHITE,
                          align="center", valign="center")

        # Power-up tokens: one colored word for each
        tokens = [
            ("HEALTH", (60, 220, 90)),
            ("2X FIRE 5S", (255, 210, 40)),
            ("SHIELD 10S", (90, 210, 255)),
            ("AIRSTRIKE", (255, 90, 40)),
        ]

        self.ui.draw_text("TOKENS:", center_x - 330, 170, 16, TEXT_GREY,
                          valign="center")

        token_x = center_x - 230
        for name, color in tokens:
            self.ui.draw_text(name, token_x, 170, 16, color, valign="center")
            token_x += 145

        # Back button
        self.ui.draw_button(
            *self.back_button, "BACK",
            hovered=self.ui.point_inside(mouse_x, mouse_y, self.back_button),
            text_size=26
        )

        glDisable(GL_BLEND)


    # ======================================
    # HANDLE INPUT
    # Returns "BACK" when the player clicks Back or presses ESC
    # ======================================

    def handle_event(self, event):

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return "BACK"

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

            mouse_x, mouse_y = event.pos
            mouse_y = self.screen_height - mouse_y

            if self.ui.point_inside(mouse_x, mouse_y, self.back_button):
                return "BACK"

        return None
