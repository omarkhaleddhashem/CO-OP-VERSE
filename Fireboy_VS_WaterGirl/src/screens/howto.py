"""How-to-play screen: key diagrams for both players and the rules."""
from ..config import W
from ..gfx import rrect, text
from ..figures import draw_figure
from ..ui import background, keycap


def draw_howto(game):
    background(game)
    text(game.L("howto_title"), W / 2, 50, 62)
    for i, kind in enumerate(("fire", "water")):
        px = 40 + i * 460
        ac = (255, 150, 60) if kind == "fire" else (100, 185, 255)
        rrect(px, 92, 420, 312, 18, (25, 22, 55), 0.82)
        rrect(px, 92, 420, 6, 3, ac, 1.0)
        text(game.L("p1" if i == 0 else "p2"), px + 210, 124, 32, ac)
        draw_figure(kind, px + 85, 350, 2.4, game.t, game.settings[kind + "_look"], 1 if i == 0 else -1)
        cx, y0 = px + 285, 205
        if i == 0:
            keycap(cx, y0, "W"); keycap(cx - 58, y0 + 58, "A")
            keycap(cx, y0 + 58, "S", dim=True); keycap(cx + 58, y0 + 58, "D")
        else:
            keycap(cx, y0, arrow="up"); keycap(cx - 58, y0 + 58, arrow="left")
            keycap(cx, y0 + 58, arrow="down", dim=True); keycap(cx + 58, y0 + 58, arrow="right")
        text(game.L("jump"), cx + 36, y0, 26, align="left")
        text(game.L("left"), cx - 58, y0 + 108, 26)
        text(game.L("right"), cx + 58, y0 + 108, 26)
    for j, key in enumerate(("g1", "g2", "g3", "g4")):
        c = [(255, 150, 60), (100, 185, 255), (150, 230, 90), (255, 255, 255)][j]
        text(game.L(key), W / 2, 436 + j * 30, 30, c)
    text(game.L("g5"), W / 2, 566, 28, (200, 200, 220))
    text(game.L("press_back"), W / 2, 612, 26, (160, 160, 190))
