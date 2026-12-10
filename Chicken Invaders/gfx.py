"""OpenGL drawing helpers: shapes, text, figures (ship/chicken), background, menus."""
import math
import random

import pygame
from OpenGL.GL import *

from constants import W, H
from settings import S

fonts = {}
tex_cache = {}


# ---------------------------------------------------------------- primitives
def col(c, a=1.0):
    glColor4f(c[0] / 255, c[1] / 255, c[2] / 255, a)


def rect(x, y, w, h, c, a=1.0):
    col(c, a)
    glBegin(GL_QUADS)
    glVertex2f(x, y); glVertex2f(x + w, y); glVertex2f(x + w, y + h); glVertex2f(x, y + h)
    glEnd()


def tri(p1, p2, p3, c):
    col(c)
    glBegin(GL_TRIANGLES)
    glVertex2f(*p1); glVertex2f(*p2); glVertex2f(*p3)
    glEnd()


def ellipse(cx, cy, rx, ry, c, seg=24):
    col(c)
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(cx, cy)
    for i in range(seg + 1):
        a = 2 * math.pi * i / seg
        glVertex2f(cx + rx * math.cos(a), cy + ry * math.sin(a))
    glEnd()


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def text(s, size, x, y, c=(255, 255, 255), center=True):
    key = (s, size)
    if key not in tex_cache:
        if len(tex_cache) > 300:
            for t_ in tex_cache.values():
                glDeleteTextures([t_[0]])
            tex_cache.clear()
        if size not in fonts:
            fonts[size] = pygame.font.Font(None, size)
        surf = fonts[size].render(s, True, (255, 255, 255))
        w, h = surf.get_size()
        tex = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, tex)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE,
                     pygame.image.tostring(surf, "RGBA", False))
        tex_cache[key] = (tex, w, h)
    tex, w, h = tex_cache[key]
    if center:
        x -= w / 2
    y -= h / 2
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, tex)
    col(c)
    glBegin(GL_QUADS)
    glTexCoord2f(0, 0); glVertex2f(x, y)
    glTexCoord2f(1, 0); glVertex2f(x + w, y)
    glTexCoord2f(1, 1); glVertex2f(x + w, y + h)
    glTexCoord2f(0, 1); glVertex2f(x, y + h)
    glEnd()
    glDisable(GL_TEXTURE_2D)


# ---------------------------------------------------------------- figures
# Figure looks: (player 1 body, accent), (player 2 body, accent)
LOOKS = [
    [((220, 60, 60), (255, 190, 60)), ((60, 120, 230), (120, 220, 255))],   # Classic
    [((60, 220, 120), (200, 255, 80)), ((230, 70, 220), (255, 160, 255))],  # Neon
    [((240, 190, 40), (255, 240, 150)), ((150, 90, 230), (210, 170, 255))],  # Gold
]


def draw_ship(x, y, player, s=1.0, flame=True):
    body, acc = LOOKS[S["look"]][player]
    tri((x - 32 * s, y + 18 * s), (x - 8 * s, y - 6 * s), (x - 8 * s, y + 18 * s), acc)
    tri((x + 32 * s, y + 18 * s), (x + 8 * s, y - 6 * s), (x + 8 * s, y + 18 * s), acc)
    if flame:
        tri((x - 6 * s, y + 20 * s), (x + 6 * s, y + 20 * s),
            (x, y + (30 + random.random() * 8) * s), (255, 150, 30))
    tri((x, y - 28 * s), (x - 15 * s, y + 20 * s), (x + 15 * s, y + 20 * s), body)
    circle(x, y - 2 * s, 5 * s, (170, 230, 255))


def draw_chicken(x, y, s=1.0, t=0.0, tint=(255, 255, 255)):
    wy = math.sin(t * 10) * 7 * s
    ellipse(x - 24 * s, y + wy, 12 * s, 7 * s, (235, 235, 235))
    ellipse(x + 24 * s, y + wy, 12 * s, 7 * s, (235, 235, 235))
    ellipse(x, y + 4 * s, 21 * s, 17 * s, tint)
    circle(x, y - 14 * s, 10 * s, tint)
    circle(x - 4 * s, y - 26 * s, 4 * s, (220, 40, 40))
    circle(x + 4 * s, y - 26 * s, 4 * s, (220, 40, 40))
    tri((x - 4 * s, y - 13 * s), (x + 4 * s, y - 13 * s), (x, y - 5 * s), (255, 160, 30))
    circle(x - 4 * s, y - 16 * s, 1.8 * s, (0, 0, 0))
    circle(x + 4 * s, y - 16 * s, 1.8 * s, (0, 0, 0))


# ---------------------------------------------------------------- scene helpers
stars = [[random.uniform(0, W), random.uniform(0, H), random.uniform(20, 90), random.choice([1, 2])]
         for _ in range(70)]


def draw_background(dt):
    for s in stars:
        s[1] += s[2] * dt
        if s[1] > H:
            s[1] = 0
            s[0] = random.uniform(0, W)
        rect(s[0], s[1], s[3], s[3], (200, 210, 255))


def draw_menu(items, sel, y0, gap, disabled=()):
    for i, label in enumerate(items):
        y = y0 + i * gap
        if i == sel:
            rect(240, y - 24, 320, 48, (255, 200, 60), 0.25)
        c = (120, 120, 120) if i in disabled else ((255, 220, 90) if i == sel else (255, 255, 255))
        text(label, 40, W / 2, y, c)
