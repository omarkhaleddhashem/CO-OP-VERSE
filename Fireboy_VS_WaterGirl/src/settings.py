"""Load / save the user settings (song, volume, language, looks) as settings.json."""
import json
from .config import SETTINGS_PATH
from .languages import LANGS
from .songs import SONGS


def load_settings():
    d = {"song": 0, "volume": 0.6, "language": "English", "fire_look": 0, "water_look": 0}
    try:
        with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
            d.update(json.load(f))
    except (OSError, ValueError):
        pass
    d["song"] = int(d["song"]) % (len(SONGS) + 1)
    d["volume"] = min(1.0, max(0.0, float(d["volume"])))
    if d["language"] not in LANGS:
        d["language"] = "English"
    d["fire_look"] = int(d["fire_look"]) % 4
    d["water_look"] = int(d["water_look"]) % 4
    return d


def save_settings(settings):
    try:
        with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
            json.dump(settings, f, indent=2)
    except OSError:
        pass
