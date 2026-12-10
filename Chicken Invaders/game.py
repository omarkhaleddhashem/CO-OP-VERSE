"""Gameplay: chickens, eggs, bullets, 2 players, waves."""
import math
import random

from pygame.locals import (K_a, K_d, K_w, K_s, K_SPACE,
                           K_LEFT, K_RIGHT, K_UP, K_DOWN, K_RETURN)

from constants import W, H
from settings import S
from texts import T
from audio import play_sfx
from save import write_save
from gfx import rect, ellipse, text, draw_ship, draw_chicken, LOOKS


class Play:
    COLS = 8

    def __init__(self, wave=1, score=0, lives=(3, 3)):
        self.wave, self.score = wave, score
        self.players = [dict(x=250 + 300 * i, y=540, lives=lives[i], cool=0.0, inv=0.0)
                        for i in range(2)]
        self.over = False
        self.t = 0.0
        self.spawn()

    def spawn(self):
        rows = min(3 + self.wave // 2, 5)
        hp = 1 + self.wave // 4
        self.ch = [dict(r=r, c=c, hp=hp) for r in range(rows) for c in range(self.COLS)]
        self.ox, self.oy, self.dir = 100.0, 70.0, 1
        self.bullets, self.eggs = [], []
        self.banner = 2.0

    def pos(self, c):
        return self.ox + c["c"] * 80, self.oy + c["r"] * 55

    def hit(self, p):
        p["lives"] -= 1
        p["inv"] = 2.0
        p["x"] = 250 if p is self.players[0] else 550
        p["y"] = 540
        play_sfx("boom")

    def update(self, dt, keys):
        self.t += dt
        self.banner = max(0, self.banner - dt)
        controls = [(K_a, K_d, K_w, K_s, K_SPACE), (K_LEFT, K_RIGHT, K_UP, K_DOWN, K_RETURN)]
        for p, (l, r, u, d, fire) in zip(self.players, controls):
            if p["lives"] <= 0:
                continue
            p["inv"] = max(0, p["inv"] - dt)
            p["cool"] -= dt
            p["x"] += (keys[r] - keys[l]) * 300 * dt
            p["y"] += (keys[d] - keys[u]) * 300 * dt
            p["x"] = max(30, min(W - 30, p["x"]))
            p["y"] = max(350, min(H - 35, p["y"]))
            if keys[fire] and p["cool"] <= 0:
                self.bullets.append([p["x"], p["y"] - 30])
                p["cool"] = 0.3
                play_sfx("shoot")

        # chickens move as a formation
        if self.ch:
            cs = [c["c"] for c in self.ch]
            left, right = self.ox + min(cs) * 80, self.ox + max(cs) * 80
            self.ox += self.dir * (50 + self.wave * 12) * dt
            if (self.dir > 0 and right > W - 35) or (self.dir < 0 and left < 35):
                self.dir *= -1
                self.oy += 18
            if random.random() < (0.8 + self.wave * 0.35) * dt:
                x, y = self.pos(random.choice(self.ch))
                self.eggs.append([x, y + 15])

        # bullets
        for b in self.bullets[:]:
            b[1] -= 500 * dt
            if b[1] < 0:
                self.bullets.remove(b)
                continue
            for c in self.ch:
                cx, cy = self.pos(c)
                if abs(b[0] - cx) < 26 and abs(b[1] - cy) < 24:
                    self.bullets.remove(b)
                    c["hp"] -= 1
                    if c["hp"] <= 0:
                        self.ch.remove(c)
                        self.score += 10
                        play_sfx("boom")
                    break

        # eggs and chicken contact
        for e in self.eggs[:]:
            e[1] += (220 + self.wave * 8) * dt
            if e[1] > H:
                self.eggs.remove(e)
                continue
            for p in self.players:
                if p["lives"] > 0 and p["inv"] <= 0 and math.hypot(e[0] - p["x"], e[1] - p["y"]) < 24:
                    self.hit(p)
                    self.eggs.remove(e)
                    break
        for p in self.players:
            if p["lives"] > 0 and p["inv"] <= 0:
                for c in self.ch:
                    cx, cy = self.pos(c)
                    if math.hypot(cx - p["x"], cy - p["y"]) < 38:
                        self.hit(p)
                        break

        # wave cleared / game over
        if not self.ch:
            self.wave += 1
            self.spawn()
            write_save(self)
        if all(p["lives"] <= 0 for p in self.players) or any(self.pos(c)[1] > H - 110 for c in self.ch):
            self.over = True

    def draw(self):
        for c in self.ch:
            x, y = self.pos(c)
            draw_chicken(x, y, 0.8, self.t, (255, 225, 150) if c["hp"] > 1 else (255, 255, 255))
        for b in self.bullets:
            rect(b[0] - 2, b[1] - 8, 4, 14, (255, 255, 120))
        for e in self.eggs:
            ellipse(e[0], e[1], 7, 10, (250, 240, 210))
        for i, p in enumerate(self.players):
            if p["lives"] > 0 and not (p["inv"] > 0 and int(p["inv"] * 10) % 2 == 0):
                draw_ship(p["x"], p["y"], i, 0.9)
        # HUD
        text(f"{T('score')}: {self.score}", 32, W / 2, 20)
        text(f"{T('wave')}: {self.wave}", 26, W / 2, 46, (200, 200, 255))
        for i, p in enumerate(self.players):
            x0 = 20 if i == 0 else W - 120
            text(T("p1") if i == 0 else T("p2"), 24, x0 + 50, 18, LOOKS[S["look"]][i][0])
            for k in range(p["lives"]):
                draw_ship(x0 + 15 + k * 32, 48, i, 0.4, flame=False)
        if self.banner > 0:
            text(f"{T('wave')} {self.wave}", 90, W / 2, H / 2 - 40, (255, 220, 90))
