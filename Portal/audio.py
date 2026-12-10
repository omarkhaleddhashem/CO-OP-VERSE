"""Portal music and click sounds (generated in code, no audio files needed)."""
import array
import math

import pygame

from constants import RATE
from settings import S

# melodies as semitone offsets from C4 (None = rest)
SONGS = [
    dict(dur=0.28, notes=[0, 4, 7, 12, 7, 4, 0, -5, 2, 5, 9, 14, 9, 5, 2, -3,
                          4, 7, 11, 16, 11, 7, 4, 0, 2, 5, 9, 14, 12, 9, 7, None]),       # Starlight
    dict(dur=0.17, notes=[0, 0, 12, 0, 7, 0, 5, 0, 3, 3, 15, 3, 10, 3, 8, 3,
                          5, 5, 17, 5, 12, 5, 10, 5, 7, 7, 19, 7, 14, 7, 12, None]),      # Arcade
    dict(dur=0.46, notes=[0, None, 7, None, 4, None, 9, None, 5, None, 12, None, 7, None, 4, None]),  # Chill
]

songs = []        # pygame Sounds
clicks = {}       # "click", "launch"
_channel = None


def _note(semi, dur, vol=0.5):
    n = int(RATE * dur)
    buf = array.array("h")
    f = 261.63 * 2 ** (semi / 12) if semi is not None else 0
    for i in range(n):
        env = min(1.0, i / 150) * max(0.0, 1 - i / n) ** 0.6
        v = (math.sin(2 * math.pi * f * i / RATE) + 0.25 * math.sin(4 * math.pi * f * i / RATE)) if f else 0
        buf.append(int(v * env * vol * 18000))
    return buf


def build_audio():
    """Generator: builds every sound, yielding progress 0..1 (used by the start-up bar)."""
    total = sum(len(s["notes"]) for s in SONGS) + 2
    done = 0
    for s in SONGS:
        buf = array.array("h")
        for semi in s["notes"]:
            buf.extend(_note(semi, s["dur"]))
            done += 1
            yield done / total
        songs.append(pygame.mixer.Sound(buffer=buf.tobytes()))
    n = int(RATE * 0.06)
    clicks["click"] = pygame.mixer.Sound(buffer=array.array("h", [
        int(7000 * math.sin(2 * math.pi * 900 * i / RATE) * (1 - i / n)) for i in range(n)]).tobytes())
    done += 1
    yield done / total
    n = int(RATE * 0.22)
    clicks["launch"] = pygame.mixer.Sound(buffer=array.array("h", [
        int(7000 * math.sin(2 * math.pi * (500 + 900 * i / n) * i / RATE) * (1 - i / n)) for i in range(n)]).tobytes())
    yield 1.0


def apply_volume():
    for s in songs:
        s.set_volume(S["volume"] / 10 * 0.5)
    for s in clicks.values():
        s.set_volume(S["volume"] / 10)


def play_music():
    """Start (or switch/stop) the background music according to the settings."""
    global _channel
    if _channel:
        _channel.stop()
        _channel = None
    if S["music"] > 0 and songs:
        apply_volume()
        _channel = songs[(S["music"] - 1) % len(songs)].play(-1)


def pause():
    """Pause only the portal music (used while a game is running)."""
    if _channel:
        _channel.pause()


def resume():
    if _channel:
        _channel.unpause()


def sfx(name):
    if S["ui_sounds"] and name in clicks:
        clicks[name].play()
