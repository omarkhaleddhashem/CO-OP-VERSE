"""The list of games. To add a new game: add a line here (and a tag_<id> text in texts.py).

id      short name used for saving favorites/stats and for the text key tag_<id>
name    title shown on the card
folder  folder name (inside the games directory) that contains the game
entry   the file that starts the game (default main.py)
accent  colour used for the card highlight
"""
import os

from constants import GAMES_DIR
from settings import D

GAMES = [
    dict(id="airhockey",    name="Air Hockey",          folder="Air Hockey",           accent=(70, 170, 255)),
    dict(id="stickman",     name="Stickman Fight",      folder="Stickman Fight",       accent=(255, 120, 90)),
    dict(id="battleground", name="Battle Ground",       folder="BattleGround",         accent=(130, 200, 90)),
    dict(id="chicken",      name="Chicken Invaders",    folder="Chicken Invaders",     accent=(255, 210, 60)),
    dict(id="fireboy",      name="Fireboy & Watergirl", folder="Fireboy_VS_WaterGirl", accent=(255, 125, 45)),
]


def game_dir(g):
    return os.path.join(GAMES_DIR, g["folder"])


def entry_path(g):
    return os.path.join(game_dir(g), g.get("entry", "main.py"))


def is_available(g):
    return os.path.isfile(entry_path(g))


def ordered(sort_mode, favorites_only):
    """Games after filtering (favorites only?) and sorting (0 A-Z, 1 most played, 2 recent)."""
    games = [g for g in GAMES if not favorites_only or g["id"] in D["favorites"]]
    if sort_mode == 1:
        games.sort(key=lambda g: (-D["plays"].get(g["id"], 0), g["name"].lower()))
    elif sort_mode == 2:
        games.sort(key=lambda g: (-D["last"].get(g["id"], 0), g["name"].lower()))
    else:
        games.sort(key=lambda g: g["name"].lower())
    return games
