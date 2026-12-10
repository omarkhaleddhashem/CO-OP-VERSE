
# ==========================================
# AUDIO.PY
# Short sound effects (the music is in SettingsPanel.py).
#
# pygame.mixer.Sound loads a whole sound into memory, so it can be
# played many times, even two at once (both tanks firing together).
# If the sound file is missing, the game still runs, just silently.
#
# ==========================================

import pygame
from pathlib import Path


class SoundEffects:

    def __init__(self):

        project_folder = Path(__file__).resolve().parent.parent
        sound_folder = project_folder / "Assets" / "sounds"

        self.shot_sound = self.load_sound(sound_folder / "shot.mp3", volume=0.6)
        self.game_over_sound = self.load_sound(sound_folder / "game_over.mp3", volume=1.5)
        self.hit_sound = self.load_sound(sound_folder / "hit.mp3", volume=0.8)


    # ======================================
    # LOAD ONE SOUND (returns None if it cannot be loaded)
    # ======================================

    def load_sound(self, path, volume):

        if not path.exists():
            print(f"Sound file not found: {path}")
            return None

        try:
            sound = pygame.mixer.Sound(str(path))
        except pygame.error as error:
            print(f"Could not load sound {path}: {error}")
            return None

        sound.set_volume(volume)

        return sound


    # ======================================
    # PLAY THE GUN SHOT (called every time a tank fires)
    # ======================================

    def play_shot(self):

        if self.shot_sound is not None:
            self.shot_sound.play()


    # ======================================
    # PLAY THE GAME-OVER VOICE (called once when a tank is destroyed)
    # ======================================

    def play_game_over(self):

        if self.game_over_sound is not None:
            self.game_over_sound.play()


    # ======================================
    # PLAY THE HIT SOUND (a shell hit the enemy tank)
    # ======================================

    def play_hit(self):

        if self.hit_sound is not None:
            self.hit_sound.play()
