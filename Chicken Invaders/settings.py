"""User settings: song, volume, language, figure look (saved to a JSON file)."""
import json

from constants import SETTINGS_FILE

S = dict(song=0, volume=7, lang=0, look=0)


def load_settings():
    try:
        with open(SETTINGS_FILE) as f:
            S.update(json.load(f))
    except Exception:
        pass


def save_settings():
    try:
        with open(SETTINGS_FILE, "w") as f:
            json.dump(S, f)
    except Exception:
        pass
