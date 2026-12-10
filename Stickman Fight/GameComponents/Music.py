# ==========================================
# MUSIC.PY
# Background music with pygame.mixer.music (streams one song from disk).
# ==========================================

import pygame
from pathlib import Path

MUSIC_FOLDER = Path(__file__).resolve().parent.parent / "music"

# (name shown in Settings, file name)
SONGS = [
    ("Street Brawl", "song1.wav"),
    ("Dojo",         "song2.wav"),
    ("Final Round",  "song3.wav"),
]


class MusicPlayer:

    def __init__(self):
        self.working = pygame.mixer.get_init() is not None   # no sound card -> stay silent

    def play(self, song_index, volume):
        if not self.working:
            return
        path = MUSIC_FOLDER / SONGS[song_index][1]
        if not path.exists():
            print("Song not found:", path)
            return
        pygame.mixer.music.load(str(path))
        pygame.mixer.music.set_volume(volume)
        pygame.mixer.music.play(-1)          # -1 = loop forever

    def set_volume(self, volume):
        if self.working:
            pygame.mixer.music.set_volume(volume)
