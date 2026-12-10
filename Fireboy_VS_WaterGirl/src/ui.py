"""Shared UI widgets: gradient background, menu pills, menu list, keyboard key caps."""
from .config import (W, H, MENU_PILL_W)
from .gfx import vgrad, tri, rrect, text
from .particles import draw_particles


def background(game):
    vgrad(0, 0, W, H, (14, 12, 34), (52, 26, 48))
    draw_particles(game)


def pill(game, x, y, w, h, sel, dim=False):
    if sel:
        rrect(x - 4, y - 4, w + 8, h + 8, 16, (255, 255, 255), 0.25)
        rrect(x, y, w, h, 13, (255, 130, 30), 0.97, c2=(50, 150, 255))
    else:
        rrect(x, y, w, h, 13, (30, 28, 62), 0.55 if dim else 0.8)


def draw_menu(game, keys, y0, cx=W / 2, width=MENU_PILL_W, dim=()):
    game.rects = []
    for i, k in enumerate(keys):
        x, y = cx - width / 2, y0 + i * 64
        pill(game, x, y, width, 52, i == game.sel, k in dim)
        text(game.L(k), cx, y + 26, 32, a=0.5 if k in dim else 1.0)
        game.rects.append((x, y, width, 52))


def keycap(x, y, label=None, arrow=None, dim=False):
    s = 52
    a = 0.35 if dim else 1.0
    rrect(x - s / 2, y - s / 2 + 4, s, s, 9, (90, 90, 110), a)
    rrect(x - s / 2, y - s / 2, s, s, 9, (235, 235, 240), a)
    dark = (35, 35, 55)
    if label:
        text(label, x, y, 40, dark, shadow=False, a=a)
    if arrow == "up":
        tri((x, y - 12), (x - 11, y + 8), (x + 11, y + 8), dark, a)
    elif arrow == "down":
        tri((x, y + 12), (x - 11, y - 8), (x + 11, y - 8), dark, a)
    elif arrow == "left":
        tri((x - 12, y), (x + 8, y - 11), (x + 8, y + 11), dark, a)
    elif arrow == "right":
        tri((x + 12, y), (x - 8, y - 11), (x - 8, y + 11), dark, a)
