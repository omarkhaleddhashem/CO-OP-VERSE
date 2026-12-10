"""Fireboy / Watergirl characters, gems and doors, built from OpenGL primitives + transforms."""
import math
from OpenGL.GL import *  # noqa
from .config import (TILE, lighten, mix, LOOKS)
from .gfx import rect, circle, tri, poly, rrect


def draw_figure(kind, x, y, scale, t, look, facing=1, walk=0.0, air=False):
    """Fireboy / Watergirl built from primitives. (x, y) = feet centre.
    Uses the modelview matrix: translate -> scale (negative x scale mirrors)."""
    _, main, dark, ha, hb = LOOKS[kind][look % 4]
    light = lighten(main, 0.38)
    glPushMatrix()
    glTranslatef(x, y, 0)
    glScalef(scale * facing, scale, 1)
    sw = math.sin(walk * 14) * 5 if walk else 0.0
    if air:
        sw = 4.0
    # hair: flames (Fireboy) or water drop + ponytail (Watergirl)
    if kind == "fire":
        for i, (dx, hh) in enumerate(((-8, 17), (0, 26), (8, 15))):
            f = math.sin(t * 10 + i * 2.1) * 3
            tri((dx - 6, -36), (dx + 6, -36), (dx + f * 0.5, -36 - hh - f), hb)
            tri((dx - 3.5, -36), (dx + 3.5, -36), (dx + f * 0.5, -36 - hh * 0.6 - f * 0.6), ha)
    else:
        circle(-13, -32, 4.5, hb)
        circle(-16.5, -25, 3.5, hb)
        circle(0, -47, 7.5, hb)
        tri((-6.5, -49), (6.5, -49), (0, -64 + math.sin(t * 5) * 1.5), hb)
        circle(-2.5, -48, 2.2, (255, 255, 255), 0.85)
    # legs, arms, body
    rrect(-9 + sw, -9, 7, 9, 2, dark)
    rrect(2 - sw, -9, 7, 9, 2, dark)
    rrect(-16, -27 + sw * 0.3, 5, 13, 2, main)
    rrect(11, -27 - sw * 0.3, 5, 13, 2, main)
    rrect(-11, -28, 22, 20, 5, main)
    rect(-11, -16, 22, 3, dark)
    # head
    circle(0, -31, 11, main)
    circle(0, -30, 8.2, light)
    # eyes
    circle(-3.8, -31.5, 3.2, (255, 255, 255)); circle(3.8, -31.5, 3.2, (255, 255, 255))
    circle(-3.0, -31.5, 1.6, (20, 20, 30));    circle(4.6, -31.5, 1.6, (20, 20, 30))
    glPopMatrix()


def draw_gem(x, y, c, t, size=1.0):
    bob = math.sin(t * 3 + x * 0.05) * 3
    glPushMatrix()
    glTranslatef(x, y + bob, 0)
    glScalef(size, size, 1)
    circle(0, 0, 14, c, 0.18)  # soft glow (alpha blending)
    poly([(0, -11), (8, -3), (0, 11), (-8, -3)], c)
    tri((0, -11), (8, -3), (0, -3), lighten(c, 0.6))
    tri((0, -11), (-8, -3), (0, -3), lighten(c, 0.3))
    glPopMatrix()


def draw_door(kind, c, r, look, t, open_=False):
    _, main, dark, ha, hb = LOOKS[kind][look % 4]
    x, y = c * TILE, r * TILE
    if open_:
        circle(x + 20, y + 14, 34, main, 0.25)
    rrect(x + 3, y - 18, 34, 58, 7, dark)
    rrect(x + 7, y - 14, 26, 54, 5, mix(main, (20, 20, 30), 0.35))
    rrect(x + 9, y - 12, 22, 50, 4, main, 0.35 if not open_ else 0.9)
    # emblem
    if kind == "fire":
        tri((x + 12, y + 8), (x + 28, y + 8), (x + 20 + math.sin(t * 8) * 1.5, y - 8), hb)
        tri((x + 15, y + 8), (x + 25, y + 8), (x + 20, y - 1), ha)
    else:
        circle(x + 20, y + 4, 7, hb)
        tri((x + 13.5, y + 2), (x + 26.5, y + 2), (x + 20, y - 10), hb)
