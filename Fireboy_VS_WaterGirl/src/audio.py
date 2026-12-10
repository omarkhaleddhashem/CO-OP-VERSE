"""Procedural chip-tune synthesiser (square/pulse/triangle/sine waves) + sound effects. No audio files."""
import array
import math
import pygame as pg
from .songs import SONGS


class Audio:
    """Procedural chip-tune synthesiser: no sound files needed."""
    def __init__(self):
        self.ok = pg.mixer.get_init() is not None
        self.rate, self.chans = 22050, 1
        if self.ok:
            self.rate, _, self.chans = pg.mixer.get_init()
        self.songs = [None, None, None]
        self.sfx = {}
        self.channel = None

    @staticmethod
    def _wave(kind, ph):
        if kind == "square":
            return 1.0 if ph < 0.5 else -1.0
        if kind == "pulse":
            return 1.0 if ph < 0.25 else -1.0
        if kind == "tri":
            return 4 * abs(ph - 0.5) - 1
        return math.sin(2 * math.pi * ph)

    def _sound(self, mono):
        if self.chans == 2:
            st = array.array("h", [0]) * (len(mono) * 2)
            st[0::2] = mono
            st[1::2] = mono
            mono = st
        return pg.mixer.Sound(buffer=mono.tobytes())

    def make_song(self, idx):
        if not self.ok:
            return
        mel, bass, step, wave = SONGS[idx]()
        rate = self.rate
        spp = int(rate * step)
        out = array.array("h")
        for m, b in zip(mel, bass):
            fm = 440.0 * 2 ** ((m - 69) / 12.0) if m else 0.0
            fb = 440.0 * 2 ** ((b - 69) / 12.0) if b else 0.0
            for s in range(spp):
                t = s / float(spp)
                v = 0.0
                if fm:
                    env = max(0.0, 1.0 - t * 0.85) * min(1.0, t * 40) * min(1.0, (1 - t) * 20)
                    v += self._wave(wave, (fm * s / rate) % 1.0) * 0.20 * env
                if fb:
                    env = min(1.0, t * 40) * min(1.0, (1 - t) * 20)
                    v += self._wave("tri", (fb * s / rate) % 1.0) * 0.30 * env
                out.append(int(v * 32767))
        self.songs[idx] = self._sound(out)

    def tone(self, notes, vol=0.35, wave="square"):
        """notes = [(f_start, f_end, seconds), ...]"""
        out = array.array("h")
        ph = 0.0
        for f0, f1, dur in notes:
            n = int(self.rate * dur)
            for s in range(n):
                f = f0 + (f1 - f0) * s / float(n)
                ph = (ph + f / self.rate) % 1.0
                out.append(int(self._wave(wave, ph) * vol * (1 - s / float(n)) * 32767))
        return self._sound(out)

    def make_sfx(self):
        if not self.ok:
            return
        self.sfx["jump"] = self.tone([(300, 620, 0.12)], 0.25)
        self.sfx["gem"] = self.tone([(880, 1320, 0.16)], 0.25, "tri")
        self.sfx["die"] = self.tone([(420, 70, 0.45)], 0.35, "pulse")
        self.sfx["win"] = self.tone([(523, 523, 0.12), (659, 659, 0.12), (784, 784, 0.12),
                                     (1047, 1047, 0.3)], 0.25, "tri")

    def play_sfx(self, name, vol):
        s = self.sfx.get(name)
        if s and vol > 0:
            s.set_volume(vol)
            s.play()

    def play_song(self, idx, vol):
        if not self.ok:
            return
        pg.mixer.stop()
        if 0 <= idx < len(self.songs) and self.songs[idx]:
            self.songs[idx].set_volume(vol)
            self.channel = self.songs[idx].play(loops=-1)

    def set_volume(self, vol):
        for s in self.songs:
            if s:
                s.set_volume(vol)
