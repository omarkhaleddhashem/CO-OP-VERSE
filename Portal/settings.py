"""Portal settings (S) and saved data (D: favorites, play counts, last played)."""
import json
import time

from constants import SETTINGS_FILE, DATA_FILE, ZOOMS
from themes import THEMES

# Every setting is stored as a small integer (an index), which keeps saving/loading simple.
DEFAULTS = dict(
    lang=0,          # 0 English, 1 Francais, 2 Espanol, 3 Deutsch
    music=1,         # 0 off, 1..3 songs
    volume=6,        # 0..10
    zoom=2,          # index into ZOOMS (2 = 100%)
    bg=0,            # index into THEMES
    layout=0,        # 0 vertical scroll, 1 horizontal scroll
    card=1,          # 0 small, 1 medium, 2 large cards
    sort=0,          # 0 A-Z, 1 most played, 2 recently played
    animated=1,      # floating bubbles in the background
    ui_sounds=1,     # click sounds
    fullscreen=0,
    use_venv=1,      # run each game with its own venv (if it has one)
)
LIMITS = dict(lang=4, music=4, volume=11, zoom=len(ZOOMS), bg=len(THEMES), layout=2,
              card=3, sort=3, animated=2, ui_sounds=2, fullscreen=2, use_venv=2)

S = dict(DEFAULTS)
D = dict(favorites=[], plays={}, last={})


def _read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def _write(path, obj):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(obj, f, indent=2)
    except Exception:
        pass


def load_all():
    for k, v in _read(SETTINGS_FILE).items():
        if k in S and isinstance(v, int):
            S[k] = max(0, min(LIMITS[k] - 1, v))
    d = _read(DATA_FILE)
    D["favorites"] = [g for g in d.get("favorites", []) if isinstance(g, str)]
    D["plays"] = {k: int(v) for k, v in d.get("plays", {}).items()}
    D["last"] = {k: float(v) for k, v in d.get("last", {}).items()}


def save_settings():
    _write(SETTINGS_FILE, S)


def save_data():
    _write(DATA_FILE, D)


def is_fav(gid):
    return gid in D["favorites"]


def toggle_fav(gid):
    if gid in D["favorites"]:
        D["favorites"].remove(gid)
    else:
        D["favorites"].append(gid)
    save_data()


def add_play(gid):
    D["plays"][gid] = D["plays"].get(gid, 0) + 1
    D["last"][gid] = time.time()
    save_data()


def reset_data():
    D["favorites"], D["plays"], D["last"] = [], {}, {}
    save_data()
