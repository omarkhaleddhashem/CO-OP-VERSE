# ==========================================
# MALLET.PY
# One player's mallet (the round handle you hit the puck with):
# keyboard movement, staying in your own half, and drawing.
#
# Drawing uses the Lab 5 transformations:
#   glTranslatef  - move the mallet to (x, y)
#   glRotatef     - spin the "star" style (see Appearance.py)
#   glPushMatrix / glPopMatrix - so the move does not affect other objects
# ==========================================

import math
from OpenGL.GL import *

from GameComponents.Drawing import draw_circle
from GameComponents.Appearance import draw_style
from GameComponents import Table

RADIUS = 28
SPEED = 7


class Mallet:

    def __init__(self, side, color, style, keys=None):
        self.side = side                  # 1 = left half, 2 = right half
        self.color = color
        self.style = style
        self.keys = keys                  # dictionary from Controls.py (None = no player)
        self.spin = 0
        self.reset()

    def reset(self):
        # Start in front of our own goal
        self.x = Table.LEFT + 80 if self.side == 1 else Table.RIGHT - 80
        self.y = Table.CENTER_Y
        self.vx = 0                       # how far we moved this frame
        self.vy = 0                       # (the puck uses it to know how hard it was hit)

    # ======================================
    # UPDATE (called once per frame)
    # keys = pygame.key.get_pressed()  (None = can't move right now)
    # ======================================

    def update(self, keys):
        self.spin += 3
        dx, dy = 0, 0
        if keys is not None and self.keys is not None:
            k = self.keys
            dx = keys[k["right"]] - keys[k["left"]]
            dy = keys[k["up"]] - keys[k["down"]]

        # Same speed when moving diagonally
        if dx != 0 and dy != 0:
            dx, dy = dx * 0.707, dy * 0.707

        old_x, old_y = self.x, self.y
        self.x += dx * SPEED
        self.y += dy * SPEED
        self.stay_in_half()
        self.vx = self.x - old_x
        self.vy = self.y - old_y

    def stay_in_half(self):
        # Each player can only move in their own half of the table
        if self.side == 1:
            min_x, max_x = Table.LEFT + RADIUS, Table.CENTER_X - RADIUS
        else:
            min_x, max_x = Table.CENTER_X + RADIUS, Table.RIGHT - RADIUS
        self.x = max(min_x, min(max_x, self.x))
        self.y = max(Table.BOTTOM + RADIUS, min(Table.TOP - RADIUS, self.y))

    # ======================================
    # DRAW
    # ======================================

    def draw(self):
        dark = tuple(c * 0.6 for c in self.color)
        light = tuple(min(1, c * 1.3 + 0.15) for c in self.color)

        glPushMatrix()
        glTranslatef(self.x, self.y, 0)

        draw_circle(4, -4, RADIUS, (0, 0, 0), alpha=0.3)        # shadow
        draw_circle(0, 0, RADIUS, dark)                          # outer edge
        draw_circle(0, 0, RADIUS * 0.88, self.color)             # top
        draw_style(self.style, RADIUS, self.color, self.spin)    # decoration
        draw_circle(0, 0, RADIUS * 0.32, dark)                   # handle
        draw_circle(-2, 2, RADIUS * 0.24, light)                 # shine on the handle

        glPopMatrix()
