# ==========================================
# MUSIC.PY
# Background music with pygame.mixer.music (streams one song from disk)
# and short sound effects with pygame.mixer.Sound.
# ==========================================

import pygame
from pathlib import Path

GAME_FOLDER = Path(__file__).resolve().parent.parent

# (name shown in Settings, file name in music/)
SONGS = [
    ("Arcade Rush", "song1.wav"),
    ("Cool Ice",    "song2.wav"),
    ("Overtime",    "song3.wav"),
]

# Sound effects in sounds/
EFFECTS = ["hit", "goal"]


class MusicPlayer:

    def __init__(self):
        self.working = pygame.mixer.get_init() is not None   # no sound card -> stay silent
        self.volume = 0.5
        self.effects = {}
        if self.working:
            for name in EFFECTS:
                path = GAME_FOLDER / "sounds" / f"{name}.wav"
                if path.exists():
                    self.effects[name] = pygame.mixer.Sound(str(path))

    def play(self, song_index, volume):
        self.volume = volume
        if not self.working:
            return
        path = GAME_FOLDER / "music" / SONGS[song_index][1]
        if not path.exists():
            print("Song not found:", path)
            return
        pygame.mixer.music.load(str(path))
        pygame.mixer.music.set_volume(volume)
        pygame.mixer.music.play(-1)          # -1 = loop forever

    def set_volume(self, volume):
        self.volume = volume
        if self.working:
            pygame.mixer.music.set_volume(volume)

    def effect(self, name):
        # Play a sound effect once (puck hit, goal horn)
        sound = self.effects.get(name)
        if sound:
            sound.set_volume(self.volume)
            sound.play()
