"""The three songs, written as note lists (MIDI numbers). Audio.make_song() turns them into sound."""


def song_fire():     # A minor, energetic
    mel = [69, 72, 76, 72, 69, 72, 76, 81, 79, 76, 72, 76, 74, 72, 71, None,
           65, 69, 72, 69, 65, 69, 72, 77, 76, 72, 69, 72, 71, 67, 71, 74]
    bass = []
    for root in (45, 45, 41, 43):
        bass += [root, None, root, root + 7, root, None, root, root + 7]
    return mel, bass, 0.20, "square"


def song_water():    # C major arpeggios, soft sine
    mel, bass = [], []
    for ch in ((60, 64, 67), (57, 60, 64), (53, 57, 60), (55, 59, 62)):
        for k in (0, 1, 2, 1, 2, 1, 2, 1):
            mel.append(ch[k] + 12)
        bass += [ch[0] - 12, None, None, None, ch[0] - 5, None, None, None]
    return mel, bass, 0.28, "sine"


def song_temple():   # D dorian, bouncy pulse
    mel = [62, None, 65, 67, 69, None, 67, 65, 62, None, 65, 67, 72, None, 69, 67,
           70, None, 69, 67, 65, None, 62, 65, 67, 69, 70, 69, 67, 65, 62, None]
    bass = []
    for root in (38, 38, 43, 41):
        bass += [root, None, root, root, root, None, root, None]
    return mel, bass, 0.17, "pulse"


SONGS = [song_fire, song_water, song_temple]
SONG_NAMES = ["Fire Dance", "Water Drops", "Temple Run"]
