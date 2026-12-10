"""Settings screen: a scrolling list of options (keyboard and mouse)."""
import pygame
from pygame.locals import K_UP, K_DOWN, K_LEFT, K_RIGHT, K_RETURN, K_KP_ENTER, K_SPACE, K_ESCAPE

from constants import ZOOMS
from gfx import rect, rrect, rrect_line, circle, tri, text, fit, logical_size, clip, unclip
from settings import S, LIMITS
from texts import T, LANGS, MUSIC_NAMES
from themes import THEMES

# (setting key, label text key)
ROWS = [
    ("lang", "o_language"), ("music", "o_music"), ("volume", "o_volume"),
    ("zoom", "o_zoom"), ("bg", "o_bg"), ("layout", "o_layout"), ("card", "o_card"),
    ("sort", "o_sort"), ("animated", "o_animated"), ("ui_sounds", "o_sounds"),
    ("fullscreen", "o_full"), ("use_venv", "o_venv"), ("reset", "o_reset"),
]
ROW_H = 50
TOP = 104


def value_text(key, reset_state):
    if key == "lang":
        return LANGS[S["lang"]]
    if key == "music":
        return T("off") if S["music"] == 0 else MUSIC_NAMES[S["music"] - 1]
    if key == "zoom":
        return "%d%%" % ZOOMS[S["zoom"]]
    if key == "bg":
        return T(THEMES[S["bg"]]["key"])
    if key == "layout":
        return T("vertical") if S["layout"] == 0 else T("horizontal")
    if key == "card":
        return T(("small", "medium", "large")[S["card"]])
    if key == "sort":
        return T(("sort_az", "sort_plays", "sort_recent")[S["sort"]])
    if key in ("animated", "ui_sounds", "fullscreen", "use_venv"):
        return T("on") if S[key] else T("off")
    if key == "reset":
        return {0: "", 1: T("reset_ask"), 2: T("reset_done")}[reset_state]
    return str(S.get(key, ""))


class SettingsView:
    def __init__(self):
        self.sel = 0
        self.scroll = 0.0
        self.target = 0.0
        self.reset_state = 0      # 0 idle, 1 asking for confirmation, 2 done
        self.reset_timer = 0.0

    # ---------------------------------------------------------------- geometry
    def _panel(self):
        lw, lh = logical_size()
        w = min(740, lw - 40)
        return (lw - w) / 2, w, lh - 50

    def _row_y(self, i):
        return TOP + i * ROW_H - self.scroll

    def _ensure_visible(self):
        _, _, bottom = self._panel()
        view = bottom - TOP
        y = self.sel * ROW_H
        if y < self.target:
            self.target = y
        elif y + ROW_H > self.target + view:
            self.target = y + ROW_H - view
        self._clamp()

    def _clamp(self):
        _, _, bottom = self._panel()
        self.target = max(0.0, min(max(0.0, len(ROWS) * ROW_H - (bottom - TOP)), self.target))

    def update(self, dt):
        self._clamp()
        self.scroll += (self.target - self.scroll) * min(1.0, dt * 14)
        if self.reset_state:
            self.reset_timer -= dt
            if self.reset_timer <= 0:
                self.reset_state = 0

    # ---------------------------------------------------------------- changing values
    def change(self, i, d):
        key = ROWS[i][0]
        if key == "reset":
            return self.press_reset()
        if key == "volume":
            S["volume"] = max(0, min(10, S["volume"] + d))
        else:
            S[key] = (S[key] + d) % LIMITS[key]
        return ("changed", key)

    def press_reset(self):
        if self.reset_state == 1:
            self.reset_state, self.reset_timer = 2, 1.8
            return ("reset",)
        self.reset_state, self.reset_timer = 1, 3.5
        return ("sound",)

    # ---------------------------------------------------------------- input
    def key(self, k):
        if k == K_ESCAPE:
            return ("back",)
        if k == K_UP:
            self.sel = (self.sel - 1) % len(ROWS)
            self._ensure_visible()
            return ("sound",)
        if k == K_DOWN:
            self.sel = (self.sel + 1) % len(ROWS)
            self._ensure_visible()
            return ("sound",)
        if k == K_LEFT:
            return self.change(self.sel, -1)
        if k in (K_RIGHT, K_RETURN, K_KP_ENTER, K_SPACE):
            return self.change(self.sel, 1)
        return None

    def wheel(self, dy):
        self.target -= dy * 60
        self._clamp()

    def _row_at(self, my):
        _, _, bottom = self._panel()
        if TOP - 4 <= my <= bottom:
            i = int((my - TOP + self.scroll) // ROW_H)
            if 0 <= i < len(ROWS):
                return i
        return None

    def mouse_move(self, pos):
        i = self._row_at(pos[1])
        if i is not None:
            self.sel = i

    def click(self, pos):
        mx, my = pos
        if 28 <= mx <= 138 and 20 <= my <= 58:
            return ("back",)
        i = self._row_at(my)
        if i is None:
            return None
        self.sel = i
        x0, w, _ = self._panel()
        vx = x0 + w - 190
        key = ROWS[i][0]
        if key == "volume" and vx - 85 <= mx <= vx + 45:
            S["volume"] = max(0, min(10, round((mx - (vx - 80)) / 120 * 10)))
            return ("changed", "volume")
        if key == "reset":
            return self.press_reset()
        return self.change(i, -1 if mx < vx else 1)

    # ---------------------------------------------------------------- drawing
    def draw(self, theme):
        lw, lh = logical_size()
        x0, w, bottom = self._panel()
        text(T("settings"), 42, lw / 2, 42, theme["text"], bold=True)
        rrect(28, 20, 110, 38, 19, theme["btn"])
        tri((50, 39), (60, 31), (60, 47), theme["text"])
        text(T("back"), 20, 100, 39, theme["text"])
        rrect(x0 - 12, TOP - 8, w + 24, bottom - TOP + 16, 16, theme["panel"], 0.55)

        clip(0, TOP - 4, lw, bottom - TOP + 8)
        vx = x0 + w - 190
        for i, (key, label) in enumerate(ROWS):
            y = self._row_y(i)
            if y + ROW_H < TOP - 10 or y > bottom + 10:
                continue
            cy = y + ROW_H / 2
            sel = i == self.sel
            if sel:
                rrect(x0, y + 3, w, ROW_H - 6, 12, theme["accent"], 0.20)
                rrect_line(x0, y + 3, w, ROW_H - 6, 12, theme["accent"], 2)
            if key == "reset":
                col = theme["accent"] if sel else theme["text"]
                text(T(label), 21, x0 + 20, cy, col, "l")
                text(value_text(key, self.reset_state), 19, x0 + w - 20, cy, theme["sub"], "r")
                continue
            text(fit(T(label), 21, w - 300), 21, x0 + 20, cy, theme["text"], "l")
            if key == "volume":
                bx = vx - 80
                rrect(bx, cy - 4, 120, 8, 4, theme["btn"])
                rrect(bx, cy - 4, 120 * S["volume"] / 10, 8, 4, theme["accent"])
                circle(bx + 120 * S["volume"] / 10, cy, 9, theme["text"])
                text(str(S["volume"]), 21, vx + 72, cy, theme["text"])
            else:
                text(fit(value_text(key, 0), 21, 150), 21, vx, cy, theme["text"])
            hi = theme["accent"] if sel else theme["sub"]
            tri((vx - 110, cy), (vx - 100, cy - 9), (vx - 100, cy + 9), hi)
            tri((vx + 110, cy), (vx + 100, cy - 9), (vx + 100, cy + 9), hi)
            if key == "bg":
                t = THEMES[S["bg"]]
                rrect(x0 + w - 395, cy - 11, 44, 22, 8, t["top"])
                rect(x0 + w - 373, cy - 11, 22, 22, t["bottom"])
                rrect_line(x0 + w - 395, cy - 11, 44, 22, 8, theme["text"], 1.5, 0.7)
        unclip()
        text(T("hint_set"), 15, lw / 2, lh - 20, theme["sub"])
