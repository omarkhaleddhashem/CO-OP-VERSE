"""Little animated pictures for each game card, drawn with OpenGL shapes (no image files needed).
Every thumbnail is drawn in a 200 x 130 box; draw_thumb() scales it to the card."""
import math

from OpenGL.GL import glPushMatrix, glPopMatrix, glTranslatef, glScalef

from gfx import rect, vgrad, rrect, circle, ellipse, ring, tri, line


# ------------------------------------------------------------------ Air Hockey
def _airhockey(t):
    vgrad(0, 0, 200, 130, (14, 28, 70), (24, 60, 120))
    rrect(18, 10, 164, 110, 12, (40, 110, 190))
    line(100, 10, 100, 120, (255, 255, 255), 2, 0.7)
    ring(100, 65, 20, (255, 255, 255), 2, 0.7)
    rect(12, 47, 9, 36, (20, 20, 30))
    rect(179, 47, 9, 36, (20, 20, 30))
    px = 100 + 42 * math.sin(t * 1.4)
    py = 65 + 24 * math.sin(t * 2.3)
    circle(px + 2, py + 3, 8, (0, 0, 0), 0.3)
    circle(px, py, 8, (25, 25, 30))
    circle(px, py, 4, (80, 80, 90))
    for mx, base, c1, c2 in ((55, 0.0, (230, 60, 60), (255, 150, 150)), (145, 1.7, (60, 120, 240), (150, 190, 255))):
        my = 65 + 22 * math.sin(t * 1.9 + base)
        circle(mx + 2, my + 3, 15, (0, 0, 0), 0.3)
        circle(mx, my, 15, c1)
        circle(mx, my, 8, c2)


# ------------------------------------------------------------------ Stickman Fight
def _stick(x, fy, c, face, hit):
    line(x, fy - 54, x, fy - 28, c, 4)
    circle(x, fy - 64, 10, c)
    line(x, fy - 28, x - 10, fy, c, 4)
    line(x, fy - 28, x + 10, fy, c, 4)
    if hit:
        line(x, fy - 48, x + face * 28, fy - 48, c, 4)
    else:
        line(x, fy - 48, x + face * 12, fy - 34, c, 4)
    line(x, fy - 48, x - face * 10, fy - 34, c, 4)


def _stickman(t):
    vgrad(0, 0, 200, 130, (40, 40, 80), (110, 70, 120))
    rect(0, 106, 200, 24, (30, 25, 45))
    phase = math.sin(t * 4)
    shake = 3 * abs(phase)
    _stick(60 + (shake if phase > 0 else 0), 106, (90, 170, 255), 1, phase > 0.3)
    _stick(140 - (shake if phase < 0 else 0), 106, (255, 110, 90), -1, phase < -0.3)
    for i in range(3):
        circle(100 + 10 * math.sin(t * 6 + i * 2), 40 + 6 * i, 2.5, (255, 240, 120), 0.8)


# ------------------------------------------------------------------ Battle Ground
def _tank(x, y, body, face):
    rect(x - 22, y - 11, 44, 22, (30, 30, 30))
    rect(x - 20, y - 14, 40, 28, body)
    rect(x - 20, y - 14, 40, 6, (255, 255, 255), 0.18)
    line(x, y, x + face * 30, y, (50, 50, 55), 5)
    circle(x, y, 9, tuple(max(0, v - 40) for v in body))


def _battleground(t):
    vgrad(0, 0, 200, 130, (120, 140, 95), (95, 115, 80))
    for x in range(10, 200, 20):
        rect(x, 6, 10, 6, (150, 90, 60))
        rect(x, 118, 10, 6, (150, 90, 60))
    rect(88, 42, 24, 46, (130, 135, 140))
    rect(88, 42, 24, 6, (190, 195, 200))
    rect(40, 20, 20, 16, (150, 110, 60))
    rect(140, 94, 20, 16, (150, 110, 60))
    _tank(34, 65, (60, 120, 230), 1)
    _tank(166, 65, (225, 70, 60), -1)
    sx = 55 + ((t * 70) % 90)
    if sx < 85 or sx > 115:
        circle(sx, 65, 3.5, (255, 230, 110))


# ------------------------------------------------------------------ Chicken Invaders
def _chicken(x, y, s, t):
    wy = math.sin(t * 10 + x) * 4 * s
    ellipse(x - 13 * s, y + wy, 7 * s, 4 * s, (235, 235, 235))
    ellipse(x + 13 * s, y + wy, 7 * s, 4 * s, (235, 235, 235))
    ellipse(x, y + 2 * s, 12 * s, 10 * s, (255, 255, 255))
    circle(x, y - 8 * s, 6 * s, (255, 255, 255))
    circle(x - 2 * s, y - 15 * s, 2.5 * s, (220, 40, 40))
    circle(x + 2 * s, y - 15 * s, 2.5 * s, (220, 40, 40))
    tri((x - 2 * s, y - 7 * s), (x + 2 * s, y - 7 * s), (x, y - 3 * s), (255, 160, 30))


def _chickens(t):
    vgrad(0, 0, 200, 130, (4, 4, 28), (24, 12, 64))
    for i in range(14):
        circle((i * 53) % 200, (i * 31 + t * 25) % 130, 1.1, (210, 220, 255))
    sway = 10 * math.sin(t * 1.2)
    for r in range(2):
        for c in range(4):
            _chicken(44 + c * 37 + sway, 26 + r * 32, 0.9, t)
    sx = 100 + 50 * math.sin(t * 0.9)
    tri((sx, 100), (sx - 12, 124), (sx + 12, 124), (225, 60, 60))
    circle(sx, 112, 3.5, (170, 230, 255))
    by = 96 - ((t * 90) % 70)
    rect(sx - 1.5, by, 3, 9, (255, 255, 120))


# ------------------------------------------------------------------ Fireboy & Watergirl
def _fireboy(t):
    vgrad(0, 0, 200, 130, (38, 24, 34), (22, 20, 46))
    for r in range(0, 130, 22):
        for c in range(-20 if (r // 22) % 2 else 0, 200, 40):
            x0, x1 = max(0, c), min(200, c + 38)
            rect(x0, r, x1 - x0, 20, (255, 255, 255), 0.03)
    rect(0, 108, 200, 22, (70, 56, 62))
    rect(70, 112, 28, 18, (255, 120, 30))          # lava
    rect(104, 112, 28, 18, (50, 130, 240))          # water
    rect(120, 78, 70, 8, (85, 70, 78))              # platform
    # fireboy
    bob = 3 * abs(math.sin(t * 5))
    x, y = 36, 108 - bob
    rrect(x - 11, y - 30, 22, 30, 6, (225, 55, 30))
    circle(x, y - 38, 10, (235, 90, 40))
    tri((x - 8, y - 44), (x + 8, y - 44), (x, y - 62 - 3 * math.sin(t * 9)), (255, 190, 40))
    # watergirl
    x, y = 164, 78 - 3 * abs(math.sin(t * 5 + 1))
    rrect(x - 11, y - 30, 22, 30, 6, (40, 120, 230))
    circle(x, y - 38, 10, (90, 170, 245))
    tri((x - 7, y - 44), (x + 7, y - 44), (x, y - 62), (150, 220, 255))
    # gems
    for gx, gy, gc in ((70, 90, (255, 120, 60)), (128, 60, (90, 190, 255))):
        yy = gy + 3 * math.sin(t * 3 + gx)
        tri((gx, yy - 7), (gx - 6, yy), (gx + 6, yy), gc)
        tri((gx - 6, yy), (gx + 6, yy), (gx, yy + 7), gc, 0.75)


def _generic(t):
    vgrad(0, 0, 200, 130, (50, 50, 70), (80, 80, 110))
    circle(100, 65, 26 + 4 * math.sin(t * 3), (255, 255, 255), 0.3)


THUMBS = dict(airhockey=_airhockey, stickman=_stickman, battleground=_battleground,
              chicken=_chickens, fireboy=_fireboy)


def draw_thumb(gid, x, y, w, h, t):
    """Draw the game's picture into the box (x, y, w, h)."""
    glPushMatrix()
    glTranslatef(x, y, 0)
    glScalef(w / 200.0, h / 130.0, 1)
    THUMBS.get(gid, _generic)(t)
    glPopMatrix()
