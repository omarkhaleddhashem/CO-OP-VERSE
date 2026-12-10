"""Gameplay: update (input, physics, hazards, gems, doors) and drawing of the level + HUD."""
import math
import random
import pygame as pg
from OpenGL.GL import *  # noqa
from ..config import (W, H, TILE, COLS, ROWS, PW, PH, lighten, LOOKS, HAZARD, KILLS)
from ..gfx import col, rect, vgrad, text
from ..figures import draw_figure, draw_gem, draw_door
from ..levels import LEVELS
from ..physics import tiles_in, overlap


def build_walls(game):
    """Static geometry is compiled into a display list ONCE per level."""
    dl = glGenLists(1)
    glNewList(dl, GL_COMPILE)
    for r in range(ROWS):
        for c in range(COLS):
            if game.grid[r][c] != "#":
                continue
            x, y = c * TILE, r * TILE
            shade = ((c * 7 + r * 13) % 5) * 2
            vgrad(x, y, TILE, TILE, (82 + shade, 70 + shade, 104 + shade), (58 + shade, 48 + shade, 78 + shade))
            rect(x, y + TILE - 2, TILE, 2, (30, 24, 46), 0.6)
            rect(x + TILE - 2, y, 2, TILE, (30, 24, 46), 0.5)
            if r > 0 and game.grid[r - 1][c] != "#":
                rect(x, y, TILE, 5, (150, 132, 178))
                rect(x, y, TILE, 2, (190, 172, 215))
    glEndList()
    return dl


def draw_hazard(game, ch, c, r):
    top, bot = HAZARD[ch]
    x, y = c * TILE, r * TILE
    glBegin(GL_TRIANGLE_STRIP)       # wavy surface: strip of triangles
    for k in range(5):
        xi = x + k * 10
        yi = y + 6 + math.sin(xi * 0.09 + game.t * 3.0) * 3
        col(top, 0.95); glVertex2f(xi, yi)
        col(bot, 0.95); glVertex2f(xi, y + TILE)
    glEnd()
    glLineWidth(2)
    col(lighten(top, 0.5), 0.9)
    glBegin(GL_LINE_STRIP)
    for k in range(5):
        xi = x + k * 10
        glVertex2f(xi, y + 6 + math.sin(xi * 0.09 + game.t * 3.0) * 3)
    glEnd()


def draw_play(game):
    vgrad(0, 0, W, H, (24, 20, 46), (46, 30, 58))
    # faint background bricks
    for r in range(1, ROWS - 2):
        for c in range(COLS):
            if (r + c) % 2 == 0:
                rect(c * TILE, r * TILE, TILE, TILE, (255, 255, 255), 0.015)
    glCallList(game.walls_dl)
    for r in range(ROWS):
        for c in range(COLS):
            ch = game.grid[r][c]
            if ch in HAZARD:
                draw_hazard(game, ch, c, r)
    # doors
    for kind in ("fire", "water"):
        p = game.fire if kind == "fire" else game.water
        dc, dr = game.doors[kind]
        op = overlap(p.rect(), (dc * TILE + 8, dr * TILE, TILE - 16, TILE))
        draw_door(kind, dc, dr, game.settings[kind + "_look"], game.t, op)
    # gems
    for c, r, kind in game.gems:
        if (r, c) not in game.collected:
            draw_gem(c * TILE + 20, r * TILE + 22, LOOKS[kind][game.settings[kind + "_look"]][1], game.t)
    # players
    for p in (game.fire, game.water):
        if game.play_state == "dead" and getattr(game, "dead_who", None) is p:
            continue
        draw_figure(p.kind, p.x + PW / 2, p.y + PH, 0.9, game.t, game.settings[p.kind + "_look"],
                    p.facing, p.walk, not p.on_ground)
    # effects
    glPointSize(5)
    glBegin(GL_POINTS)
    for e in game.effects:
        col(e[5], min(1.0, e[4] * 2)); glVertex2f(e[0], e[1])
    glEnd()
    # HUD bar over the top wall row
    rect(0, 0, W, TILE, (10, 8, 24), 0.85)
    text("%s %d/%d" % (game.L("level"), game.level_idx + 1, len(LEVELS)), 20, 20, 32, align="left")
    text("%s %02d:%04.1f" % (game.L("time"), game.time // 60, game.time % 60), W / 2, 20, 32)
    for i, kind in enumerate(("fire", "water")):
        gx = W - 190 + i * 95
        draw_gem(gx, 20, LOOKS[kind][game.settings[kind + "_look"]][1], 0, 0.85)
        n = sum(1 for (r, c) in game.collected if any(g[0] == c and g[1] == r and g[2] == kind for g in game.gems))
        text("%d/%d" % (n, game.n_gems[kind]), gx + 18, 20, 30, align="left")
    if game.play_state == "dead":
        rect(0, 0, W, H, (0, 0, 0), 0.45)
        text(game.L("dead"), W / 2, H / 2, 52, (255, 120, 90))
    elif game.play_state == "complete":
        rect(0, 0, W, H, (0, 0, 0), 0.5)
        text(game.L("complete"), W / 2, H / 2 - 20, 64, (255, 230, 120))
        text(game.L("cont"), W / 2, H / 2 + 40, 34)


def update_play(game, dt):
    # particles / effects always move
    for e in game.effects:
        e[0] += e[2] * dt; e[1] += e[3] * dt; e[3] += 400 * dt; e[4] -= dt
    game.effects = [e for e in game.effects if e[4] > 0]
    if game.state != "play":
        return
    if game.play_state == "dead":
        return
    if game.play_state == "complete":
        return
    game.time += dt
    k = pg.key.get_pressed()
    if game.fire.update(dt, game.grid, k[pg.K_a], k[pg.K_d], k[pg.K_w]):
        game.audio.play_sfx("jump", game.vol() * 0.6)
    if game.water.update(dt, game.grid, k[pg.K_LEFT], k[pg.K_RIGHT], k[pg.K_UP]):
        game.audio.play_sfx("jump", game.vol() * 0.6)

    for p in (game.fire, game.water):
        # hazards (slightly smaller box so it feels fair)
        for c, r in tiles_in(p.x + 5, p.y + 10, PW - 10, PH - 12):
            if 0 <= c < COLS and 0 <= r < ROWS and game.grid[r][c] in KILLS[p.kind]:
                kill(game, p)
                return
        # gems
        for c, r, kind in game.gems:
            if kind == p.kind and (r, c) not in game.collected:
                if overlap(p.rect(), (c * TILE + 8, r * TILE + 8, 24, 24)):
                    game.collected.add((r, c))
                    game.audio.play_sfx("gem", game.vol())
                    burst(game, c * TILE + 20, r * TILE + 20, LOOKS[kind][game.settings[kind + "_look"]][1], 10)
    # doors
    at = 0
    for p in (game.fire, game.water):
        dc, dr = game.doors[p.kind]
        if overlap(p.rect(), (dc * TILE + 8, dr * TILE, TILE - 16, TILE)):
            at += 1
    if at == 2:
        game.play_state = "complete"
        game.audio.play_sfx("win", game.vol())
        if game.level_idx + 1 >= len(LEVELS):
            game.next_level()


def burst(game, x, y, c, n=14):
    for _ in range(n):
        a = random.uniform(0, 6.28)
        s = random.uniform(40, 180)
        game.effects.append([x, y, math.cos(a) * s, math.sin(a) * s - 40, random.uniform(0.4, 0.9), c])


def kill(game, p):
    game.play_state = "dead"
    game.audio.play_sfx("die", game.vol())
    burst(game, p.x + PW / 2, p.y + PH / 2, LOOKS[p.kind][game.settings[p.kind + "_look"]][1], 30)
    game.dead_who = p
