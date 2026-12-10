"""Pause overlay."""
from ..config import (W, H, PAUSE_KEYS)
from ..gfx import rect, text
from ..ui import draw_menu


def draw_pause(game):
    rect(0, 0, W, H, (0, 0, 0), 0.6)
    text(game.L("paused"), W / 2, 130, 70)
    draw_menu(game, PAUSE_KEYS, 190)
