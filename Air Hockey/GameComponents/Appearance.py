# ==========================================
# APPEARANCE.PY
# The colours and styles a mallet can have,
# and the code that draws each style on top of the mallet.
# ==========================================

import math
from OpenGL.GL import *
from GameComponents.Drawing import draw_circle

# (name key for the Language file, RGB colour)
COLORS = [
    ("blue",   (0.25, 0.55, 1.00)),
    ("red",    (1.00, 0.30, 0.30)),
    ("green",  (0.30, 0.90, 0.40)),
    ("yellow", (1.00, 0.85, 0.20)),
    ("purple", (0.75, 0.40, 1.00)),
    ("white",  (0.95, 0.95, 0.95)),
]

STYLES = ["classic", "ring", "star", "target"]


def draw_star(radius, color):
    # A 5-point star: 10 corners, every second one is closer to the centre
    glColor3f(*color)
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(0, 0)
    for i in range(11):
        r = radius if i % 2 == 0 else radius * 0.45
        angle = math.radians(90 + i * 36)
        glVertex2f(math.cos(angle) * r, math.sin(angle) * r)
    glEnd()


def draw_style(name, radius, color, spin):
    # Called with the mallet's centre already at (0, 0) (see Mallet.draw).
    # spin = angle in degrees that grows every frame, used by "star".
    white = (1, 1, 1)
    if name == "ring":
        draw_circle(0, 0, radius * 0.72, white, filled=False)
        draw_circle(0, 0, radius * 0.68, white, filled=False)

    elif name == "star":
        glPushMatrix()
        glRotatef(spin, 0, 0, 1)            # Lab 5: rotate the star around the centre
        draw_star(radius * 0.8, white)
        glPopMatrix()

    elif name == "target":
        draw_circle(0, 0, radius * 0.8, white)
        draw_circle(0, 0, radius * 0.6, color)
        draw_circle(0, 0, radius * 0.4, white)
