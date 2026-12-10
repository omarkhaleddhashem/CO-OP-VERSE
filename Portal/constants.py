"""Portal constants and file locations."""
import os

PORTAL_DIR = os.path.dirname(os.path.abspath(__file__))

# The games live in sibling folders:  12th Project/Air Hockey, 12th Project/BattleGround, ...
# (put the Portal folder next to them). Override with the PORTAL_GAMES_DIR environment variable.
GAMES_DIR = os.environ.get("PORTAL_GAMES_DIR", os.path.dirname(PORTAL_DIR))

SETTINGS_FILE = os.path.join(PORTAL_DIR, "portal_settings.json")
DATA_FILE = os.path.join(PORTAL_DIR, "portal_data.json")      # favorites + play history
LOG_DIR = os.path.join(PORTAL_DIR, "logs")                      # one log per game

WIN_W, WIN_H = 1100, 700       # default window size
ZOOMS = [75, 90, 100, 110, 125, 150]   # "screen zoom" choices (percent)
RATE = 22050                   # audio sample rate
