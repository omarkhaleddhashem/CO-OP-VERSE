"""Final victory screen."""
import math
from ..config import W
from ..gfx import rect, text
from ..figures import draw_figure
from ..ui import background


def draw_win(game):
    background(game)
    text(game.L("win_title"), W / 2, 110, 110, (255, 220, 90))
    text("%s: %02d:%04.1f" % (game.L("win_sub"), game.time // 60, game.time % 60), W / 2, 200, 44)
    rect(0, 470, W, 170, (40, 32, 70)); rect(0, 470, W, 5, (120, 105, 160))
    for i, kind in enumerate(("fire", "water")):
        jump = abs(math.sin(game.t * 4 + i * 1.5)) * 50       # celebration hop
        draw_figure(kind, W / 2 - 110 + i * 220, 470 - jump, 3.4, game.t, game.settings[kind + "_look"],
                    1 if i == 0 else -1, 0, jump > 3)
    text(game.L("back_menu"), W / 2, 580, 34)
