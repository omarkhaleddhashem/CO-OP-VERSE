# ==========================================
# GAMESETTINGS.PY
# One object that remembers everything the player chose in Settings.
# Every screen gets the same object, so a change in Settings is seen
# right away by the menu (language) and by the match (colours).
# ==========================================

from GameComponents.Appearance import COLORS, STYLES


class GameSettings:

    def __init__(self):
        self.song = 0            # index into Music.SONGS
        self.volume = 0.5        # 0.0 .. 1.0 (music and sound effects)
        self.language = 0        # index into Language.LANGUAGES

        # Each player has a mallet colour and style (indexes into Appearance lists)
        self.p1_color = 0
        self.p1_style = 0
        self.p2_color = 1
        self.p2_style = 2

    def player_color(self, player):
        index = self.p1_color if player == 1 else self.p2_color
        return COLORS[index][1]

    def player_style(self, player):
        index = self.p1_style if player == 1 else self.p2_style
        return STYLES[index]
