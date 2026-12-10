"""App: screen flow (loading -> home -> how/settings/game -> pause/over)."""
import math

from OpenGL.GL import *
from pygame.locals import (K_UP, K_DOWN, K_LEFT, K_RIGHT, K_RETURN, K_ESCAPE, K_p)

from constants import W, H
from settings import S, load_settings, save_settings
from texts import T, LANG_CODES, LANG_NAMES
from audio import SONGS, build_audio, apply_volume, play_song
from save import has_save, write_save, read_save
from game import Play
from gfx import (rect, text, draw_ship, draw_chicken, draw_background,
                 draw_menu, LOOKS)


class App:
    def __init__(self):
        self.state = "loading"
        self.sel = 0
        self.set_sel = 0
        self.pause_sel = 0
        self.msg, self.msg_t = "", 0.0
        self.game = None
        self.t = 0.0
        self.progress = 0.0
        self.loader = build_audio()
        self.load_time = 0.0

    def flash(self, m):
        self.msg, self.msg_t = m, 1.5

    # ---------------------------------------------------------------- input
    def key(self, k):
        if self.state == "loading":
            return
        if self.state == "home":
            if k == K_UP:
                self.sel = (self.sel - 1) % 4
            elif k == K_DOWN:
                self.sel = (self.sel + 1) % 4
            elif k == K_RETURN:
                self.activate(self.sel)
        elif self.state == "how":
            if k in (K_ESCAPE, K_RETURN):
                self.state = "home"
        elif self.state == "settings":
            if k == K_ESCAPE:
                save_settings()
                self.state = "home"
            elif k == K_UP:
                self.set_sel = (self.set_sel - 1) % 4
            elif k == K_DOWN:
                self.set_sel = (self.set_sel + 1) % 4
            elif k in (K_LEFT, K_RIGHT):
                d = 1 if k == K_RIGHT else -1
                if self.set_sel == 0:
                    S["song"] = (S["song"] + d) % len(SONGS)
                    play_song()
                elif self.set_sel == 1:
                    S["volume"] = max(0, min(10, S["volume"] + d))
                    apply_volume()
                elif self.set_sel == 2:
                    S["lang"] = (S["lang"] + d) % len(LANG_CODES)
                else:
                    S["look"] = (S["look"] + d) % len(LOOKS)
        elif self.state == "game":
            if k in (K_ESCAPE, K_p):
                self.state, self.pause_sel = "pause", 0
        elif self.state == "pause":
            if k in (K_ESCAPE, K_p):
                self.state = "game"
            elif k == K_UP:
                self.pause_sel = (self.pause_sel - 1) % 3
            elif k == K_DOWN:
                self.pause_sel = (self.pause_sel + 1) % 3
            elif k == K_RETURN:
                if self.pause_sel == 0:
                    self.state = "game"
                elif self.pause_sel == 1:
                    write_save(self.game)
                    self.flash(T("saved"))
                else:
                    self.state = "home"
        elif self.state == "over":
            if k == K_RETURN:
                self.state = "home"

    def activate(self, i):
        if i == 0:
            data = read_save()
            if data:
                self.game = Play(data["wave"], data["score"], tuple(data["lives"]))
                self.state = "game"
            else:
                self.flash(T("nosave"))
        elif i == 1:
            self.game = Play()
            self.state = "game"
        elif i == 2:
            self.state = "how"
        else:
            self.state = "settings"

    def mouse(self, pos, click):
        if self.state == "home":
            for i in range(4):
                y = 290 + i * 65
                if 240 < pos[0] < 560 and y - 24 < pos[1] < y + 24:
                    self.sel = i
                    if click:
                        self.activate(i)

    # ---------------------------------------------------------------- update
    def update(self, dt, keys):
        self.t += dt
        self.msg_t = max(0, self.msg_t - dt)
        if self.state == "loading":
            self.load_time += dt
            try:
                self.progress = next(self.loader)
            except StopIteration:
                self.progress = 1.0
                if self.load_time > 2.5:
                    load_settings()
                    play_song()
                    self.state = "home"
        elif self.state == "game":
            self.game.update(dt, keys)
            if self.game.over:
                self.state = "over"

    # ---------------------------------------------------------------- draw
    def figures(self, y, spread, s):
        draw_ship(W / 2 - spread, y + math.sin(self.t * 3) * 6, 0, s)
        draw_chicken(W / 2 + spread, y + math.sin(self.t * 3 + 1) * 6, s * 1.3, self.t)

    def draw(self, dt):
        glClearColor(0.02, 0.02, 0.1, 1)
        glClear(GL_COLOR_BUFFER_BIT)
        draw_background(dt)
        st = self.state
        if st == "loading":
            text(T("title"), 80, W / 2, 130, (255, 210, 60))
            self.figures(280, 130, 2.0)
            rect(200, 440, 400, 22, (60, 60, 90))
            rect(200, 440, 400 * self.progress, 22, (255, 200, 60))
            text(T("loading"), 32, W / 2, 490)
        elif st == "home":
            text(T("title"), 70, W / 2, 80, (255, 210, 60))
            draw_ship(130, 90, 0, 1.2)
            draw_chicken(W - 130, 90, 1.3, self.t)
            draw_menu([T("load"), T("new"), T("how"), T("settings")], self.sel, 290, 65,
                      disabled=() if has_save() else (0,))
            if self.msg_t > 0:
                text(self.msg, 30, W / 2, 560, (255, 120, 120))
        elif st == "how":
            text(T("how"), 60, W / 2, 70, (255, 210, 60))
            text(T("goal"), 32, W / 2, 130)
            draw_ship(150, 250, 0, 1.4)
            text(T("p1"), 36, 150, 320, LOOKS[S["look"]][0][0])
            text(f"{T('move')}: W A S D", 28, 150, 360)
            text(f"{T('shoot')}: SPACE", 28, 150, 390)
            draw_ship(W - 150, 250, 1, 1.4)
            text(T("p2"), 36, W - 150, 320, LOOKS[S["look"]][1][0])
            text(f"{T('move')}: ARROWS", 28, W - 150, 360)
            text(f"{T('shoot')}: ENTER", 28, W - 150, 390)
            draw_chicken(W / 2, 250, 1.8, self.t)
            text(T("back"), 26, W / 2, 560, (180, 180, 180))
        elif st == "settings":
            text(T("settings"), 60, W / 2, 70, (255, 210, 60))
            rows = [(T("song"), SONGS[S["song"]]["name"]),
                    (T("volume"), f"{S['volume']} / 10"),
                    (T("language"), LANG_NAMES[S["lang"]]),
                    (T("look"), T("looks")[S["look"]])]
            for i, (a, b) in enumerate(rows):
                y = 190 + i * 70
                if i == self.set_sel:
                    rect(130, y - 26, 540, 52, (255, 200, 60), 0.25)
                c = (255, 220, 90) if i == self.set_sel else (255, 255, 255)
                text(a, 36, 150, y, c, center=False)
                text(f"<  {b}  >", 36, 520, y, c)
            draw_ship(300, 500, 0, 1.2)
            draw_ship(500, 500, 1, 1.2)
            text(T("back"), 26, W / 2, 568, (180, 180, 180))
        elif st in ("game", "pause", "over"):
            self.game.draw()
            if st == "pause":
                rect(0, 0, W, H, (0, 0, 0), 0.6)
                text(T("paused"), 70, W / 2, 180, (255, 210, 60))
                draw_menu([T("resume"), T("save"), T("tomenu")], self.pause_sel, 290, 65)
                if self.msg_t > 0:
                    text(self.msg, 30, W / 2, 520, (120, 255, 120))
            if st == "over":
                rect(0, 0, W, H, (0, 0, 0), 0.65)
                text(T("gameover"), 80, W / 2, 220, (255, 90, 90))
                text(f"{T('final')}: {self.game.score}", 44, W / 2, 310)
                text(T("enter"), 32, W / 2, 400, (255, 220, 90))
