"""Game class: window/OpenGL setup, main loop, state machine (loading/home/howto/settings/play/pause/win), events."""
import os
import pygame as pg
from OpenGL.GL import *  # noqa
from .config import (SAVE_PATH, W, H, COLS, ROWS, SETTINGS_KEYS, HOME_KEYS, PAUSE_KEYS)
from .gfx import init_text, rect, rrect, text
from .languages import LANGS, LANG_NAMES
from .audio import Audio
from .songs import SONGS
from .levels import LEVELS
from .player import Player
from .settings import load_settings, save_settings as write_settings
from .particles import new_particle, update_particles
from .saves import save_game, load_game
from .screens.loading import draw_loading, update_loading
from .screens.home import draw_home
from .screens.howto import draw_howto
from .screens.settings_screen import draw_settings
from .screens.play import draw_play, update_play, build_walls
from .screens.pause import draw_pause
from .screens.win import draw_win


class Game:
    def __init__(self):
        pg.mixer.pre_init(22050, -16, 1, 512)
        pg.init()
        pg.display.set_caption("Fireboy & Watergirl  -  OpenGL")
        try:
            pg.display.gl_set_attribute(pg.GL_MULTISAMPLEBUFFERS, 1)
            pg.display.gl_set_attribute(pg.GL_MULTISAMPLESAMPLES, 4)
            pg.display.set_mode((W, H), pg.DOUBLEBUF | pg.OPENGL)
        except pg.error:                      # driver without multisampling
            pg.display.gl_set_attribute(pg.GL_MULTISAMPLEBUFFERS, 0)
            pg.display.gl_set_attribute(pg.GL_MULTISAMPLESAMPLES, 0)
            pg.display.set_mode((W, H), pg.DOUBLEBUF | pg.OPENGL)

        # ---- OpenGL state: 2D orthographic projection, y pointing DOWN ----
        glViewport(0, 0, W, H)
        glMatrixMode(GL_PROJECTION); glLoadIdentity()
        glOrtho(0, W, H, 0, -1, 1)
        glMatrixMode(GL_MODELVIEW); glLoadIdentity()
        glDisable(GL_DEPTH_TEST)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glEnable(GL_POINT_SMOOTH)
        try:
            glEnable(GL_MULTISAMPLE)
        except Exception:
            pass
        glClearColor(0.05, 0.04, 0.10, 1)

        init_text()
        self.clock = pg.time.Clock()
        self.audio = Audio()
        self.settings = load_settings()
        self.t = 0.0
        self.state = "loading"
        self.fade = 1.0
        self.sel = 0
        self.rects = []
        self.toast = ("", 0.0)
        self.has_save = os.path.exists(SAVE_PATH)
        self.running = True
        self.walls_dl = None
        self.effects = []
        self.particles = [new_particle(True) for _ in range(55)]
        # loading screen bookkeeping
        self.steps = ([lambda i=i: self.audio.make_song(i) for i in range(3)] +
                      [self.audio.make_sfx, lambda: None])
        self.step_i = 0
        self.progress = 0.0
        self.load_time = 0.0
        # play bookkeeping
        self.level_idx = 0
        self.time = 0.0
        self.play_state = "running"
        self.collected = set()
        self.dead_timer = 0.0

    def L(self, key):
        return LANGS[self.settings["language"]][key]

    def save_game(self, progress_only=False):
        save_game(self, progress_only)

    def load_game(self):
        load_game(self)

    def set_state(self, s):
        self.state = s
        self.sel = 0
        self.fade = 1.0
        self.rects = []

    def say(self, msg):
        self.toast = (msg, 2.0)

    def save_settings(self):
        write_settings(self.settings)

    def vol(self):
        return self.settings["volume"]

    def apply_music(self):
        self.audio.play_song(self.settings["song"], self.vol())

    def run(self):
        while self.running:
            dt = min(self.clock.tick(60) / 1000.0, 0.05)
            for e in pg.event.get():
                self.handle(e)
            self.update(dt)
            self.draw()
            pg.display.flip()
        pg.quit()

    def hit(self, pos):
        for i, (x, y, w, h) in enumerate(self.rects):
            if x <= pos[0] <= x + w and y <= pos[1] <= y + h:
                return i
        return None

    def handle(self, e):
        if e.type == pg.QUIT:
            self.running = False
        elif e.type == pg.MOUSEMOTION and self.state in ("home", "settings", "pause"):
            i = self.hit(e.pos)
            if i is not None:
                self.sel = i
        elif e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
            if self.state in ("home", "settings", "pause"):
                i = self.hit(e.pos)
                if i is not None:
                    self.sel = i
                    self.activate(i, e.pos[0])
            elif self.state == "howto":
                self.set_state("home")
        elif e.type == pg.KEYDOWN:
            self.on_key(e.key)

    def on_key(self, k):
        up = k in (pg.K_UP, pg.K_w)
        down = k in (pg.K_DOWN, pg.K_s)
        left = k in (pg.K_LEFT, pg.K_a)
        right = k in (pg.K_RIGHT, pg.K_d)
        ok = k in (pg.K_RETURN, pg.K_KP_ENTER, pg.K_SPACE)
        s = self.state
        if s in ("home", "settings", "pause"):
            n = len(self.menu_keys())
            if up:
                self.sel = (self.sel - 1) % n
            elif down:
                self.sel = (self.sel + 1) % n
            elif s == "settings" and (left or right) and SETTINGS_KEYS[self.sel] != "back":
                self.adjust(SETTINGS_KEYS[self.sel], -1 if left else 1)
            elif ok:
                self.activate(self.sel, None)
            elif k == pg.K_ESCAPE:
                if s == "settings":
                    self.save_settings(); self.set_state("home")
                elif s == "pause":
                    self.state = "play"
        elif s == "howto":
            if ok or k == pg.K_ESCAPE:
                self.set_state("home")
        elif s == "win":
            if ok or k == pg.K_ESCAPE:
                self.set_state("home")
        elif s == "play":
            if k == pg.K_ESCAPE:
                self.state = "pause"; self.sel = 0
            elif k == pg.K_r and self.play_state != "complete":
                self.start_level(self.level_idx, keep_time=True)
            elif ok and self.play_state == "complete":
                self.next_level()

    def menu_keys(self):
        return {"home": HOME_KEYS, "settings": SETTINGS_KEYS, "pause": PAUSE_KEYS}[self.state]

    def activate(self, i, mouse_x):
        k = self.menu_keys()[i]
        if self.state == "home":
            if k == "load":
                if self.has_save:
                    self.load_game()
                else:
                    self.say(self.L("no_save"))
            elif k == "new":
                self.new_game()
            elif k == "howto":
                self.set_state("howto")
            elif k == "settings":
                self.set_state("settings")
            elif k == "quit":
                self.running = False
        elif self.state == "settings":
            if k == "back":
                self.save_settings(); self.set_state("home")
            else:
                d = 1
                if mouse_x is not None and mouse_x < 120 + 410:   # left of the value = previous
                    d = -1
                self.adjust(k, d)
        elif self.state == "pause":
            if k == "resume":
                self.state = "play"
            elif k == "save":
                self.save_game(); self.state = "play"
            elif k == "restart":
                self.start_level(self.level_idx, keep_time=True); self.state = "play"
            elif k == "mainmenu":
                self.has_save = os.path.exists(SAVE_PATH)
                self.set_state("home")

    def adjust(self, key, d):
        s = self.settings
        if key == "song":
            s["song"] = (s["song"] + d) % (len(SONGS) + 1)
            self.apply_music()
        elif key == "volume":
            s["volume"] = min(1.0, max(0.0, round(s["volume"] + 0.1 * d, 1)))
            self.audio.set_volume(s["volume"])
        elif key == "language":
            s["language"] = LANG_NAMES[(LANG_NAMES.index(s["language"]) + d) % len(LANG_NAMES)]
        elif key in ("fire_look", "water_look"):
            s[key] = (s[key] + d) % 4
        self.save_settings()

    def new_game(self):
        self.time = 0.0
        self.start_level(0)
        self.set_state("play")

    def start_level(self, idx, keep_time=False):
        self.level_idx = idx
        g = LEVELS[idx]()
        self.gems, self.doors, spawn = [], {}, {}
        for r in range(ROWS):
            for c in range(COLS):
                ch = g[r][c]
                if ch in "rb":
                    self.gems.append((c, r, "fire" if ch == "r" else "water")); g[r][c] = "."
                elif ch in "FA":
                    self.doors["fire" if ch == "F" else "water"] = (c, r); g[r][c] = "."
                elif ch in "12":
                    spawn["fire" if ch == "1" else "water"] = (c, r); g[r][c] = "."
        self.grid = g
        self.spawn = spawn
        self.fire = Player("fire", *spawn["fire"])
        self.water = Player("water", *spawn["water"])
        self.collected = set()
        self.play_state = "running"
        self.effects = []
        self.n_gems = {k: sum(1 for x in self.gems if x[2] == k) for k in ("fire", "water")}
        if self.walls_dl is not None:
            glDeleteLists(self.walls_dl, 1)
        self.walls_dl = build_walls(self)

    def next_level(self):
        if self.level_idx + 1 < len(LEVELS):
            nxt = self.level_idx + 1
            self.start_level(nxt, keep_time=True)
            self.save_game(progress_only=True)
        else:
            self.audio.play_sfx("win", self.vol())
            self.set_state("win")

    def update(self, dt):
        self.t += dt
        self.fade = max(0.0, self.fade - dt * 2.5)
        if self.toast[1] > 0:
            self.toast = (self.toast[0], self.toast[1] - dt)
        update_particles(self, dt)
        if self.state == "loading":
            update_loading(self, dt)
        elif self.state == "play":
            update_play(self, dt)

    def draw(self):
        glClear(GL_COLOR_BUFFER_BIT)
        glLoadIdentity()
        s = self.state
        if s == "loading":
            draw_loading(self)
        elif s == "home":
            draw_home(self)
        elif s == "howto":
            draw_howto(self)
        elif s == "settings":
            draw_settings(self)
        elif s in ("play", "pause"):
            draw_play(self)
            if s == "pause":
                draw_pause(self)
        elif s == "win":
            draw_win(self)
        if self.toast[1] > 0:
            a = min(1.0, self.toast[1])
            rrect(W / 2 - 190, H - 70, 380, 44, 12, (20, 20, 30), 0.85 * a)
            text(self.toast[0], W / 2, H - 48, 30, (255, 255, 255), a=a)
        if self.fade > 0:
            rect(0, 0, W, H, (0, 0, 0), self.fade)
