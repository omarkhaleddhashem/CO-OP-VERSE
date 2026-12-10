"""Home screen: header, filter tabs, and the game cards (vertical grid or horizontal row)."""
import math

import pygame
from pygame.locals import (K_UP, K_DOWN, K_LEFT, K_RIGHT, K_RETURN, K_KP_ENTER,
                           K_SPACE, K_f, K_s, K_TAB)

import gfx
from gfx import (rect, rrect, rrect_line, circle, star, tri, text, fit, text_width,
                 clip, unclip, logical_size)
from games import ordered, is_available
from settings import S, D, is_fav
from texts import T
from thumbs import draw_thumb

CARD_SIZES = [(168, 152), (214, 192), (268, 238)]
GAP = 22
TOP = 132            # where the card area starts
HEADER_BTN = (150, 40)


class HomeView:
    def __init__(self):
        self.filter = 0              # 0 all, 1 favorites
        self.sel_id = None
        self.scroll = 0.0
        self.target = 0.0
        self.hover = None            # ("card", i) / ("star", i) / ("settings",) / ("tab", n) / ...

    # ---------------------------------------------------------------- layout
    def games(self):
        return ordered(S["sort"], self.filter == 1)

    def card_size(self):
        return CARD_SIZES[S["card"]]

    def layout(self, n):
        """Returns (rects, max_scroll). rects[i] = (x, y, w, h) of card i at the current scroll."""
        lw, lh = logical_size()
        cw, ch = self.card_size()
        view_h = lh - TOP - 40
        rects = []
        if S["layout"] == 0:                                   # vertical grid
            cols = max(1, min(max(1, n), int((lw - 56 + GAP) // (cw + GAP))))
            x0 = (lw - (cols * cw + (cols - 1) * GAP)) / 2
            rows = math.ceil(n / cols) if n else 0
            content_h = rows * ch + max(0, rows - 1) * GAP + 40
            max_scroll = max(0.0, content_h - view_h)
            for i in range(n):
                rects.append((x0 + (i % cols) * (cw + GAP),
                              TOP + 18 + (i // cols) * (ch + GAP) - self.scroll, cw, ch))
        else:                                                  # horizontal row
            total = n * cw + max(0, n - 1) * GAP
            if total <= lw - 100:
                base, max_scroll = (lw - total) / 2, 0.0
            else:
                base, max_scroll = 50 - self.scroll, total + 100 - lw
            y = TOP + max(10, (view_h - ch) / 2)
            for i in range(n):
                rects.append((base + i * (cw + GAP), y, cw, ch))
        return rects, max_scroll

    def _nav_buttons(self):
        lw, _ = logical_size()
        return dict(settings=(lw - 28 - HEADER_BTN[0], 18, HEADER_BTN[0], HEADER_BTN[1]),
                    tab0=(28, 82, 170, 34), tab1=(206, 82, 170, 34))

    def _star_center(self, r):
        return r[0] + r[2] - 28, r[1] + 28

    # ---------------------------------------------------------------- updates
    def _clamp(self, max_scroll):
        self.target = max(0.0, min(max_scroll, self.target))

    def update(self, dt):
        games = self.games()
        if games and self.sel_id not in [g["id"] for g in games]:
            self.sel_id = games[0]["id"]
        _, max_scroll = self.layout(len(games))
        self._clamp(max_scroll)
        self.scroll += (self.target - self.scroll) * min(1.0, dt * 12)
        self.scroll = max(0.0, min(max_scroll, self.scroll))

    def _ensure_visible(self):
        """Scroll so the selected card is fully on screen (keyboard navigation)."""
        games = self.games()
        ids = [g["id"] for g in games]
        if self.sel_id not in ids:
            return
        saved = self.scroll
        self.scroll = 0.0
        rects, max_scroll = self.layout(len(games))
        self.scroll = saved
        x, y, w, h = rects[ids.index(self.sel_id)]
        lw, lh = logical_size()
        if S["layout"] == 0:
            bottom = lh - 40
            if y - self.target < TOP + 8:
                self.target = y - (TOP + 18)
            elif y + h - self.target > bottom - 8:
                self.target = y + h - (bottom - 18)
        else:
            if x - self.target < 30:
                self.target = x - 50
            elif x + w - self.target > lw - 30:
                self.target = x + w - (lw - 50)
        self._clamp(max_scroll)

    # ---------------------------------------------------------------- input
    def key(self, k):
        games = self.games()
        ids = [g["id"] for g in games]
        if k == K_TAB:
            self.filter = 1 - self.filter
            self.scroll = self.target = 0.0
            return ("sound",)
        if k == K_s:
            return ("settings",)
        if not games:
            return None
        i = ids.index(self.sel_id) if self.sel_id in ids else 0
        if k in (K_RETURN, K_KP_ENTER, K_SPACE):
            return ("launch", games[i])
        if k == K_f:
            return ("fav", games[i])
        n = len(games)
        if S["layout"] == 0:
            lw, _ = logical_size()
            cw, _ = self.card_size()
            cols = max(1, min(n, int((lw - 56 + GAP) // (cw + GAP))))
        else:
            cols = 10 ** 6
        step = {K_LEFT: -1, K_RIGHT: 1,
                K_UP: -cols if cols < n else 0, K_DOWN: cols if cols < n else 0}.get(k)
        if step:
            j = i + step
            if 0 <= j < n:
                self.sel_id = ids[j]
                self._ensure_visible()
                return ("sound",)
        return None

    def wheel(self, dx, dy):
        n = len(self.games())
        _, max_scroll = self.layout(n)
        if S["layout"] == 0:
            self.target -= dy * 70
        else:
            self.target -= (dy or dx) * 90
        self._clamp(max_scroll)

    def _hit(self, pos, rects, games):
        """What is under the mouse? Returns a hover tuple or None."""
        mx, my = pos
        nb = self._nav_buttons()
        for name, r in nb.items():
            if r[0] <= mx <= r[0] + r[2] and r[1] <= my <= r[1] + r[3]:
                return ("settings",) if name == "settings" else ("tab", int(name[-1]))
        lw, lh = logical_size()
        _, max_scroll = self.layout(len(games))
        if S["layout"] == 1 and max_scroll > 0:
            cy = TOP + (lh - TOP - 40) / 2
            if math.hypot(mx - 28, my - cy) < 22 and self.scroll > 1:
                return ("arrow", -1)
            if math.hypot(mx - (lw - 28), my - cy) < 22 and self.scroll < max_scroll - 1:
                return ("arrow", 1)
        if TOP - 6 <= my <= lh - 36:
            for i, r in enumerate(rects):
                if r[0] <= mx <= r[0] + r[2] and r[1] <= my <= r[1] + r[3]:
                    sx, sy = self._star_center(r)
                    if math.hypot(mx - sx, my - sy) < 17:
                        return ("star", i)
                    return ("card", i)
        return None

    def mouse_move(self, pos):
        games = self.games()
        rects, _ = self.layout(len(games))
        self.hover = self._hit(pos, rects, games)
        if self.hover and self.hover[0] in ("card", "star"):
            self.sel_id = games[self.hover[1]]["id"]

    def click(self, pos):
        games = self.games()
        rects, max_scroll = self.layout(len(games))
        h = self._hit(pos, rects, games)
        if not h:
            return None
        if h[0] == "settings":
            return ("settings",)
        if h[0] == "tab":
            if self.filter != h[1]:
                self.filter = h[1]
                self.scroll = self.target = 0.0
            return ("sound",)
        if h[0] == "arrow":
            cw, _ = self.card_size()
            self.target += h[1] * (cw + GAP) * 2
            self._clamp(max_scroll)
            return ("sound",)
        if h[0] == "star":
            return ("fav", games[h[1]])
        return ("launch", games[h[1]])

    # ---------------------------------------------------------------- drawing
    def draw(self, t, theme):
        lw, lh = logical_size()
        games = self.games()
        rects, max_scroll = self.layout(len(games))
        self._draw_header(theme, t)

        clip(0, TOP - 4, lw, lh - TOP - 34)
        for i, g in enumerate(games):
            self._draw_card(g, rects[i], g["id"] == self.sel_id, theme, t)
        unclip()

        if not games:
            text(T("no_favs"), 24, lw / 2, TOP + 120, theme["sub"])
        # scroll helpers
        if S["layout"] == 0 and max_scroll > 0:
            view_h = lh - TOP - 40
            bar_h = max(40, view_h * view_h / (view_h + max_scroll))
            bar_y = TOP + (view_h - bar_h) * (self.scroll / max_scroll)
            rrect(lw - 10, bar_y, 5, bar_h, 2.5, theme["text"], 0.35)
        if S["layout"] == 1 and max_scroll > 0:
            cy = TOP + (lh - TOP - 40) / 2
            for side, x, on in ((-1, 28, self.scroll > 1), (1, lw - 28, self.scroll < max_scroll - 1)):
                if on:
                    hov = self.hover == ("arrow", side)
                    circle(x, cy, 22, theme["btn_hi"] if hov else theme["btn"], 0.95)
                    tri((x + side * -6, cy - 9), (x + side * -6, cy + 9), (x + side * 7, cy), theme["text"])
        text(T("hint_home"), 15, lw / 2, lh - 18, theme["sub"])

    def _draw_header(self, theme, t):
        lw, _ = logical_size()
        acc = theme["accent"]
        # little gamepad logo
        rrect(28, 22, 58, 34, 14, acc)
        rect(40, 36, 16, 5, theme["top"]); rect(45.5, 30.5, 5, 16, theme["top"])
        circle(68, 33, 3.5, theme["top"]); circle(75, 41, 3.5, theme["top"])
        text(T("title"), 40, 102, 40, theme["text"], "l", bold=True)
        nb = self._nav_buttons()
        # settings button
        r = nb["settings"]
        hov = self.hover == ("settings",)
        rrect(r[0], r[1], r[2], r[3], 20, theme["btn_hi"] if hov else theme["btn"])
        # gear-ish icon
        gx, gy = r[0] + 24, r[1] + r[3] / 2
        for k in range(8):
            a = k * math.pi / 4 + t * 0.4
            circle(gx + 9 * math.cos(a), gy + 9 * math.sin(a), 2.6, theme["text"])
        circle(gx, gy, 7, theme["text"])
        circle(gx, gy, 3.2, theme["btn_hi"] if hov else theme["btn"])
        text(T("settings"), 21, r[0] + 40, gy, theme["text"], "l")
        # tabs
        favs = len([1 for gid in D["favorites"]])
        labels = ["%s (%d)" % (T("all"), len(ordered(0, False))), "%s (%d)" % (T("favorites"), favs)]
        for n in range(2):
            r = nb["tab%d" % n]
            active = self.filter == n
            hov = self.hover == ("tab", n)
            rrect(r[0], r[1], r[2], r[3], 17, acc if active else (theme["btn_hi"] if hov else theme["btn"]))
            text(labels[n], 20, r[0] + r[2] / 2, r[1] + r[3] / 2,
                 theme["top"] if active else theme["text"], bold=active)
        sort_names = [T("sort_az"), T("sort_plays"), T("sort_recent")]
        text("%s: %s" % (T("sort_by"), sort_names[S["sort"]]), 18, lw - 28, 99, theme["sub"], "r")

    def _draw_card(self, g, r, selected, theme, t):
        x, y, w, h = r
        lift = 5 if selected else 0
        y -= lift
        gid = g["id"]
        avail = is_available(g)
        acc = g["accent"]
        rrect(x + 2, y + 8, w, h, 14, (0, 0, 0), 0.28 if selected else 0.18)
        rrect(x, y, w, h, 14, theme["card"])
        th = int(h * 0.60)
        draw_thumb(gid, x + 8, y + 8, w - 16, th, t)
        if not avail:
            rect(x + 8, y + 8, w - 16, th, (0, 0, 0), 0.65)
            text(fit(T("missing"), 15, w - 28), 15, x + w / 2, y + 8 + th / 2, (255, 255, 255))
        if selected:
            rrect_line(x, y, w, h, 14, acc, 3)
        # favorite star
        sx, sy = x + w - 28, y + 28
        circle(sx, sy, 15, (0, 0, 0), 0.38)
        if is_fav(gid):
            star(sx, sy, 11, (255, 215, 60))
        else:
            star(sx, sy, 11, (255, 255, 255), 0.35)
        # plays badge
        n = D["plays"].get(gid, 0)
        if n:
            label = "x%d" % n
            bw = text_width(label, 15) + 16
            rrect(x + 14, y + th - 14, bw, 20, 10, (0, 0, 0), 0.5)
            text(label, 15, x + 14 + bw / 2, y + th - 4, (255, 255, 255))
        # title + description
        big = w >= 210
        text(fit(g["name"], 23 if big else 19, w - 28, True), 23 if big else 19,
             x + 14, y + th + 26, theme["text"], "l", bold=True)
        text(fit(T("tag_" + gid), 15 if big else 13, w - 28), 15 if big else 13,
             x + 14, y + th + 48, theme["sub"], "l")
        if selected and avail:
            bw = 74
            rrect(x + w - bw - 16, y + 8 + th - 32, bw, 24, 12, acc)
            text(T("play"), 15, x + w - bw / 2 - 16, y + 8 + th - 20, (20, 20, 30), bold=True)
