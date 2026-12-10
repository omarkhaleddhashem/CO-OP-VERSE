"""Home screen: title, animated characters and the main menu."""
from ..config import (W, HOME_KEYS)
from ..gfx import text
from ..figures import draw_figure
from ..ui import background, draw_menu


def draw_home(game):
    background(game)
    text("FIREBOY", W / 2 - 38, 80, 80, (255, 140, 40), align="right")
    text("&", W / 2, 80, 64)
    text("WATERGIRL", W / 2 + 38, 80, 80, (80, 170, 255), align="left")
    draw_figure("fire", 150, 560, 3.4, game.t, game.settings["fire_look"], 1)
    draw_figure("water", W - 150, 560, 3.4, game.t, game.settings["water_look"], -1)
    dim = ("load",) if not game.has_save else ()
    draw_menu(game, HOME_KEYS, 160, dim=dim)
