"""Saved game: wave, score and each player's lives (JSON file)."""
import json
import os

from constants import SAVE_FILE


def has_save():
    return os.path.exists(SAVE_FILE)


def write_save(game):
    try:
        with open(SAVE_FILE, "w") as f:
            json.dump(dict(wave=game.wave, score=game.score,
                           lives=[p["lives"] for p in game.players]), f)
    except Exception:
        pass


def read_save():
    try:
        with open(SAVE_FILE) as f:
            return json.load(f)
    except Exception:
        return None
