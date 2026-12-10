"""The portal application: window, screen flow (home / settings / game running), events."""
import math
import random

import pygame
from pygame.locals import (DOUBLEBUF, OPENGL, RESIZABLE, FULLSCREEN, QUIT, KEYDOWN,
                           MOUSEMOTION, MOUSEBUTTONDOWN, MOUSEWHEEL, VIDEORESIZE,
                           K_ESCAPE, K_F11, K_PLUS, K_EQUALS, K_MINUS, K_KP_PLUS, K_KP_MINUS,
                           KMOD_CTRL)
from OpenGL.GL import glClearColor, glClear, GL_COLOR_BUFFER_BIT

import audio
import gfx
from constants import WIN_W, WIN_H, ZOOMS
from games import is_available
from gfx import rect, vgrad, rrect, circle, text, fit, logical_size
from home import HomeView
from launcher import Launcher
from settings import S, load_all, save_settings, toggle_fav, add_play, reset_data
from settings_view import SettingsView
from texts import T
from themes import get_theme
from thumbs import draw_thumb


class App:
    def __init__(self):
        load_all()
        self.state = "home"          # home / settings / running
        self.home = HomeView()
        self.sett = SettingsView()
        self.launcher = Launcher()
        self.t = 0.0
        self.toast = None            # [text, colour, seconds left]
        self.win_size = (WIN_W, WIN_H)
        self.bubbles = [[random.random(), random.random(), random.uniform(10, 46),
                         random.uniform(0.01, 0.04), random.uniform(0, 6)] for _ in range(26)]
        self.apply_display()
        self.startup()
        audio.play_music()

    # ---------------------------------------------------------------- window
    def apply_display(self):
        flags = DOUBLEBUF | OPENGL
        if S["fullscreen"]:
            pygame.display.set_mode((0, 0), flags | FULLSCREEN)
        else:
            pygame.display.set_mode(self.win_size, flags | RESIZABLE)
        pygame.display.set_caption(T("title"))
        gfx.reset_textures()
        gfx.init_gl()

    def zoom(self):
        return ZOOMS[S["zoom"]] / 100.0

    def begin_frame(self):
        w, h = pygame.display.get_window_size()
        gfx.setup_view(w, h, self.zoom())
        return get_theme(S["bg"])

    def startup(self):
        """Build the sounds while showing a small loading bar."""
        for progress in audio.build_audio():
            pygame.event.pump()
            theme = self.begin_frame()
            lw, lh = logical_size()
            glClearColor(0, 0, 0, 1)
            glClear(GL_COLOR_BUFFER_BIT)
            self.draw_background(theme, 0, 0)
            text(T("title"), 48, lw / 2, lh / 2 - 50, theme["text"], bold=True)
            rrect(lw / 2 - 160, lh / 2 + 6, 320, 14, 7, theme["btn"])
            rrect(lw / 2 - 160, lh / 2 + 6, max(14, 320 * progress), 14, 7, theme["accent"])
            pygame.display.flip()
        audio.apply_volume()

    # ---------------------------------------------------------------- helpers
    def say(self, msg, color=(255, 255, 255), seconds=3.0):
        self.toast = [msg, color, seconds]

    def launch(self, g):
        if not is_available(g):
            self.say(T("missing") + ": " + g["folder"], (255, 150, 130))
            return
        err = self.launcher.start(g, bool(S["use_venv"]))
        if err:
            self.say("%s: %s" % (g["name"], err), (255, 150, 130), 5)
            return
        add_play(g["id"])
        audio.sfx("launch")
        audio.pause()
        self.state = "running"

    def handle(self, res):
        if not res:
            return
        kind = res[0]
        if kind == "sound":
            audio.sfx("click")
        elif kind == "settings":
            audio.sfx("click")
            self.state = "settings"
        elif kind == "back":
            audio.sfx("click")
            save_settings()
            self.state = "home"
        elif kind == "launch":
            self.launch(res[1])
        elif kind == "fav":
            toggle_fav(res[1]["id"])
            audio.sfx("click")
        elif kind == "reset":
            reset_data()
            audio.sfx("click")
        elif kind == "changed":
            self.on_changed(res[1])

    def on_changed(self, key):
        save_settings()
        if key == "music":
            audio.play_music()
        elif key == "volume":
            audio.apply_volume()
        elif key == "fullscreen":
            self.apply_display()
        elif key == "lang":
            pygame.display.set_caption(T("title"))
        audio.sfx("click")

    def change_zoom(self, d):
        S["zoom"] = max(0, min(len(ZOOMS) - 1, S["zoom"] + d))
        save_settings()

    # ---------------------------------------------------------------- events
    def mpos(self, pos):
        z = self.zoom()
        return pos[0] / z, pos[1] / z

    def on_event(self, e):
        if e.type == VIDEORESIZE and not S["fullscreen"]:
            self.win_size = (max(480, e.w), max(360, e.h))
        elif e.type == KEYDOWN:
            if e.key == K_F11:
                S["fullscreen"] = 1 - S["fullscreen"]
                self.on_changed("fullscreen")
            elif e.mod & KMOD_CTRL and e.key in (K_PLUS, K_EQUALS, K_KP_PLUS):
                self.change_zoom(1)
            elif e.mod & KMOD_CTRL and e.key in (K_MINUS, K_KP_MINUS):
                self.change_zoom(-1)
            elif self.state == "home":
                self.handle(self.home.key(e.key))
            elif self.state == "settings":
                self.handle(self.sett.key(e.key))
            elif self.state == "running" and e.key == K_ESCAPE:
                self.launcher.stop()
        elif e.type == MOUSEMOTION:
            p = self.mpos(e.pos)
            if self.state == "home":
                self.home.mouse_move(p)
            elif self.state == "settings":
                self.sett.mouse_move(p)
        elif e.type == MOUSEBUTTONDOWN and e.button == 1:
            p = self.mpos(e.pos)
            if self.state == "home":
                self.handle(self.home.click(p))
            elif self.state == "settings":
                self.handle(self.sett.click(p))
        elif e.type == MOUSEWHEEL:
            if self.state == "home":
                self.home.wheel(e.x, e.y)
            elif self.state == "settings":
                self.sett.wheel(e.y)

    # ---------------------------------------------------------------- update
    def update(self, dt):
        self.t += dt
        if self.toast:
            self.toast[2] -= dt
            if self.toast[2] <= 0:
                self.toast = None
        if self.state == "running":
            code = self.launcher.poll()
            if code is not None:
                g = self.launcher.game
                audio.resume()
                self.state = "home"
                if code != 0 and not self.launcher.stopped_by_user:
                    self.say(T("failed", name=g["name"], id=g["id"]), (255, 150, 130), 7)
        elif self.state == "home":
            self.home.update(dt)
        elif self.state == "settings":
            self.sett.update(dt)

    # ---------------------------------------------------------------- drawing
    def draw_background(self, theme, t, dt):
        lw, lh = logical_size()
        vgrad(0, 0, lw, lh, theme["top"], theme["bottom"])
        if S["animated"]:
            for b in self.bubbles:
                b[1] -= b[3] * dt
                if b[1] < -0.1:
                    b[1], b[0] = 1.1, random.random()
                x = b[0] * lw + 18 * math.sin(t * 0.6 + b[4])
                circle(x, b[1] * lh, b[2], theme["accent"], 0.07)

    def draw(self, dt):
        theme = self.begin_frame()
        glClearColor(0, 0, 0, 1)
        glClear(GL_COLOR_BUFFER_BIT)
        self.draw_background(theme, self.t, dt)
        if self.state == "settings":
            self.sett.draw(theme)
        else:
            self.home.draw(self.t, theme)
            if self.state == "running":
                self.draw_running(theme)
        if self.toast:
            lw, lh = logical_size()
            msg = fit(self.toast[0], 20, lw - 80)
            w = gfx.text_width(msg, 20) + 40
            alpha = min(1.0, self.toast[2] * 2)
            rrect(lw / 2 - w / 2, lh - 74, w, 36, 18, (20, 20, 30), 0.88 * alpha)
            text(msg, 20, lw / 2, lh - 56, self.toast[1], a=alpha)

    def draw_running(self, theme):
        lw, lh = logical_size()
        g = self.launcher.game
        rect(0, 0, lw, lh, (0, 0, 0), 0.62)
        pw, ph = 480, 330
        x, y = (lw - pw) / 2, (lh - ph) / 2
        rrect(x, y, pw, ph, 18, theme["panel"])
        draw_thumb(g["id"], x + 120, y + 24, 240, 156, self.t)
        text(T("playing", name=g["name"]), 28, lw / 2, y + 210, theme["text"], bold=True)
        text(fit(T("running"), 17, pw - 40), 17, lw / 2, y + 242, theme["sub"])
        text(fit(T("stop_hint"), 16, pw - 40), 16, lw / 2, y + 296, theme["sub"])
        for k in range(8):                                    # spinner
            a = self.t * 5 + k * math.pi / 4
            circle(lw / 2 + 14 * math.cos(a), y + 268 + 14 * math.sin(a), 2 + k * 0.25, theme["accent"], 0.25 + k * 0.09)

    # ---------------------------------------------------------------- main loop
    def run(self):
        clock = pygame.time.Clock()
        while True:
            dt = min(clock.tick(30 if self.state == "running" else 60) / 1000.0, 0.05)
            for e in pygame.event.get():
                if e.type == QUIT:
                    save_settings()
                    return
                self.on_event(e)
            self.update(dt)
            self.draw(dt)
            pygame.display.flip()
