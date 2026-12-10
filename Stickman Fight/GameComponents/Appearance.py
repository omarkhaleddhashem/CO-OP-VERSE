# ==========================================
# APPEARANCE.PY
# The colours and head accessories a stickman can wear,
# and the code that draws each accessory on the head.
# ==========================================

from OpenGL.GL import *
from GameComponents.Drawing import draw_rect, draw_circle, draw_line

# (name key for the Language file, RGB colour)
COLORS = [
    ("blue",   (0.25, 0.55, 1.00)),
    ("red",    (1.00, 0.30, 0.30)),
    ("green",  (0.30, 0.90, 0.40)),
    ("yellow", (1.00, 0.85, 0.20)),
    ("purple", (0.75, 0.40, 1.00)),
    ("white",  (0.95, 0.95, 0.95)),
]

ACCESSORIES = ["none", "headband", "cap", "crown"]


def draw_accessory(name, head_x, head_y, radius, color):
    # (head_x, head_y) is the centre of the head.
    # The stickman is already flipped to face left/right, so +x is "forward".
    if name == "headband":
        draw_rect(head_x - radius, head_y + 2, radius * 2, 5, color)
        # two ribbon ends flying behind the head
        draw_line(head_x - radius, head_y + 5, head_x - radius - 12, head_y - 2, color, 3)
        draw_line(head_x - radius, head_y + 5, head_x - radius - 10, head_y + 10, color, 3)

    elif name == "cap":
        draw_rect(head_x - radius, head_y + radius * 0.35, radius * 2, radius * 0.75, color)
        draw_rect(head_x, head_y + radius * 0.35, radius * 1.7, 4, color)   # visor in front

    elif name == "crown":
        gold = (1.0, 0.8, 0.1)
        base = head_y + radius - 2
        glColor3f(*gold)
        glBegin(GL_POLYGON)
        glVertex2f(head_x - radius, base)
        glVertex2f(head_x + radius, base)
        glVertex2f(head_x + radius, base + 14)
        glVertex2f(head_x + radius * 0.5, base + 6)
        glVertex2f(head_x, base + 16)
        glVertex2f(head_x - radius * 0.5, base + 6)
        glVertex2f(head_x - radius, base + 14)
        glEnd()
        draw_circle(head_x, base + 16, 2.5, (1, 0.2, 0.2))
