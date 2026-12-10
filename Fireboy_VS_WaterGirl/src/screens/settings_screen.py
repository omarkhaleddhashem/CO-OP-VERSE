"""Settings screen: song, volume, language, looks + live character preview."""
from ..config import (W, LOOKS, SETTINGS_KEYS)
from ..gfx import rect, circle, tri, rrect, text
from ..figures import draw_figure
from ..ui import background, pill
from ..songs import SONGS, SONG_NAMES


def draw_settings(game):
    background(game)
    text(game.L("set_title"), W / 2, 60, 64)
    cx, width = 400, 560
    x0 = cx - width / 2
    game.rects = []
    s = game.settings
    for i, k in enumerate(SETTINGS_KEYS):
        y = 118 + i * 66
        sel = i == game.sel
        pill(game, x0, y, width, 54, sel)
        game.rects.append((x0, y, width, 54))
        if k == "back":
            text(game.L("back"), cx, y + 27, 34)
            continue
        text(game.L(k), x0 + 24, y + 27, 30, align="left")
        vx = x0 + 410
        if k == "song":
            val = game.L("off") if s["song"] >= len(SONGS) else SONG_NAMES[s["song"]]
            text(val, vx, y + 27, 30)
        elif k == "volume":
            n = int(round(s["volume"] * 10))
            for b in range(10):
                bx = vx - 60 + b * 12
                hgt = 8 + b * 1.8
                rect(bx, y + 40 - hgt, 9, hgt, (255, 255, 255) if b < n else (255, 255, 255), 0.95 if b < n else 0.25)
        elif k == "language":
            text(s["language"], vx, y + 27, 30)
        else:
            kind = "fire" if k == "fire_look" else "water"
            name = LOOKS[kind][s[k]][0]
            text(game.L(name), vx, y + 27, 30)
            circle(vx - 76, y + 27, 8, LOOKS[kind][s[k]][1])
        tri((vx - 104, y + 27), (vx - 92, y + 18), (vx - 92, y + 36), (255, 255, 255), 0.9)
        tri((vx + 104, y + 27), (vx + 92, y + 18), (vx + 92, y + 36), (255, 255, 255), 0.9)
    # live preview of the two figures
    rrect(712, 150, 236, 300, 18, (25, 22, 55), 0.6)
    rect(724, 392, 212, 4, (120, 105, 160))
    draw_figure("fire", 785, 392, 2.2, game.t, s["fire_look"], 1)
    draw_figure("water", 880, 392, 2.2, game.t, s["water_look"], -1)
    text("Fireboy", 785, 425, 26, (255, 150, 60))
    text("Watergirl", 880, 425, 26, (100, 185, 255))
