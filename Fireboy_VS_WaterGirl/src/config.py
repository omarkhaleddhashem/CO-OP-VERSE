"""Constants: window size, physics, file paths, colours, character looks, hazards, menu keys."""
import os


# ------------------------------------------------------------------ constants
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # project folder
SAVE_PATH = os.path.join(BASE, "savegame.json")
SETTINGS_PATH = os.path.join(BASE, "settings.json")

W, H = 960, 640
TILE = 40
COLS, ROWS = W // TILE, H // TILE          # 24 x 16 tiles

SPEED = 220.0       # horizontal speed (px/s)
GRAVITY = 2000.0    # px/s^2
JUMP = 680.0        # initial jump speed (px/s)  -> ~2.9 tiles high
MAX_FALL = 850.0
PW, PH = 26, 38     # player hit-box

# --------------------------------------------------------------------- colours
def lighten(c, k):
    return tuple(int(v + (255 - v) * k) for v in c)


def mix(c1, c2, k):
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))


# (name key, main, dark, hair/flame light, hair/flame strong)
FIRE_LOOKS = [
    ("c_red",    (225, 55, 30),  (150, 25, 15), (255, 220, 70),  (255, 120, 25)),
    ("c_gold",   (235, 170, 20), (170, 110, 10), (255, 245, 150), (255, 190, 30)),
    ("c_pink",   (230, 60, 140), (150, 30, 90),  (255, 170, 220), (255, 90, 170)),
    ("c_purple", (140, 60, 210), (85, 30, 140),  (230, 170, 255), (180, 90, 255)),
]
WATER_LOOKS = [
    ("c_blue",  (40, 120, 230),  (20, 70, 160),   (180, 235, 255), (90, 190, 255)),
    ("c_cyan",  (20, 190, 200),  (10, 125, 140),  (200, 255, 250), (80, 230, 230)),
    ("c_green", (50, 190, 90),   (25, 125, 55),   (190, 255, 200), (110, 230, 140)),
    ("c_white", (210, 225, 240), (140, 160, 190), (255, 255, 255), (190, 215, 255)),
]
LOOKS = {"fire": FIRE_LOOKS, "water": WATER_LOOKS}

# hazards: tile char -> (top colour, bottom colour)
HAZARD = {
    "L": ((255, 150, 40), (190, 30, 10)),     # lava  (kills Watergirl)
    "W": ((90, 175, 255), (20, 70, 190)),     # water (kills Fireboy)
    "G": ((140, 225, 80), (40, 120, 30)),     # goo   (kills both)
}
KILLS = {"fire": "WG", "water": "LG"}

MENU_PILL_W = 420
SETTINGS_KEYS = ["song", "volume", "language", "fire_look", "water_look", "back"]
HOME_KEYS = ["load", "new", "howto", "settings", "quit"]
PAUSE_KEYS = ["resume", "save", "restart", "mainmenu"]
