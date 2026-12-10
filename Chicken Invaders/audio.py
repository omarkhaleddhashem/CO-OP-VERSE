"""Generated music and sound effects (no audio files needed)."""
import array
import math
import random

import pygame

from constants import RATE
from settings import S

SONGS = [
    dict(name="Cosmic Run", dur=0.22, notes=[261.6, 329.6, 392, 523.3, 392, 329.6, 261.6, 0,
                                             293.7, 349.2, 440, 587.3, 440, 349.2, 293.7, 0]),
    dict(name="Funky Farm", dur=0.20, notes=[392, 392, 440, 392, 523.3, 493.9, 0, 392,
                                             392, 440, 392, 587.3, 523.3, 0, 392, 0]),
    dict(name="Deep Space", dur=0.40, notes=[130.8, 196, 261.6, 196, 146.8, 220, 293.7, 220]),
]

songs = []   # pygame Sounds, same order as SONGS
sfx = {}     # "shoot", "boom"
channel = None


def synth_note(f, dur, vol=0.5):
    n = int(RATE * dur)
    buf = array.array("h")
    for i in range(n):
        t = i / RATE
        env = min(1.0, i / 200) * max(0.0, 1 - i / n) ** 0.5
        v = (math.sin(2 * math.pi * f * t) + 0.3 * math.sin(4 * math.pi * f * t)) if f else 0
        buf.append(int(v * env * vol * 20000))
    return buf


def build_audio():
    """Generator: builds all sounds and yields progress 0..1 (drives the loading bar)."""
    total = sum(len(s["notes"]) for s in SONGS) + 2
    done = 0
    for s in SONGS:
        buf = array.array("h")
        for f in s["notes"]:
            buf.extend(synth_note(f, s["dur"]))
            done += 1
            yield done / total
        songs.append(pygame.mixer.Sound(buffer=buf.tobytes()))
    n = int(RATE * 0.12)
    sfx["shoot"] = pygame.mixer.Sound(buffer=array.array("h", [
        int(8000 * math.sin(2 * math.pi * (900 - 600 * i / n) * i / RATE) * (1 - i / n))
        for i in range(n)]).tobytes())
    done += 1
    yield done / total
    n = int(RATE * 0.3)
    sfx["boom"] = pygame.mixer.Sound(buffer=array.array("h", [
        int(random.uniform(-1, 1) * 9000 * (1 - i / n) ** 2) for i in range(n)]).tobytes())
    yield 1.0


def apply_volume():
    for s in songs:
        s.set_volume(S["volume"] / 10 * 0.5)
    for s in sfx.values():
        s.set_volume(S["volume"] / 10)


def play_song():
    global channel
    if channel:
        channel.stop()
    if songs:
        apply_volume()
        channel = songs[S["song"] % len(songs)].play(-1)


def play_sfx(name):
    if name in sfx:
        sfx[name].play()
