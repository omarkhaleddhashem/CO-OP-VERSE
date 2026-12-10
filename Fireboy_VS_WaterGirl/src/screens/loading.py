"""Loading screen: walking characters + progress bar; synthesises music while loading."""
import math
from ..config import W
from ..gfx import rect, rrect, text
from ..figures import draw_figure
from ..ui import background


def update_loading(game, dt):
    game.load_time += dt
    if game.step_i < len(game.steps) and game.load_time > 0.3:
        game.steps[game.step_i]()          # one heavy task per frame
        game.step_i += 1
    target = game.step_i / float(len(game.steps))
    # never faster than 2.6 s in total so the screen is visible
    game.progress = min(target, game.progress + dt / 2.6)
    if game.progress >= 1.0 and game.load_time > 3.0:
        game.apply_music()
        game.set_state("home")


def draw_loading(game):
    background(game)
    text("FIREBOY", W / 2 - 25, 110, 84, (255, 140, 40), align="right")
    text("&", W / 2, 110, 70)
    text("WATERGIRL", W / 2 + 25, 110, 84, (80, 170, 255), align="left")
    # floor
    rect(0, 470, W, 170, (40, 32, 70))
    rect(0, 470, W, 5, (120, 105, 160))
    # figures walk towards each other (modelview transforms + animation)
    k = 0.5 - 0.5 * math.cos(game.progress * math.pi)   # eased
    fx = 120 + k * 250
    wx = W - 120 - k * 250
    draw_figure("fire", fx, 470, 3.0, game.t, game.settings["fire_look"], 1, game.t, False)
    draw_figure("water", wx, 470, 3.0, game.t, game.settings["water_look"], -1, game.t, False)
    # progress bar
    bw = 520
    x, y = W / 2 - bw / 2, 540
    rrect(x - 4, y - 4, bw + 8, 34, 12, (255, 255, 255), 0.18)
    rrect(x, y, bw, 26, 10, (20, 18, 40), 0.9)
    if game.progress > 0.02:
        rrect(x, y, bw * game.progress, 26, 10, (255, 130, 30), 1.0, c2=(50, 150, 255))
    dots = "." * (int(game.t * 3) % 4)
    text(game.L("loading").rstrip(".") + dots, W / 2, 592, 32)
    text("%d%%" % int(game.progress * 100), W / 2, y + 13, 24)
