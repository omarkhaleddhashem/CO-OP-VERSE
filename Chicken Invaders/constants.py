"""Shared constants."""
import os

W, H = 800, 600
RATE = 22050

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAVE_FILE = os.path.join(BASE_DIR, "chicken_save.json")
SETTINGS_FILE = os.path.join(BASE_DIR, "chicken_settings.json")
