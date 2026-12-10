# ==========================================
# GAMESETTINGS.PY
# One object that remembers everything the player chose in Settings.
# Every screen gets the same object, so a change in Settings is seen
# right away by the menu (language) and by the fight (colours).
# ==========================================

from GameComponents.Appearance import COLORS, ACCESSORIES


class GameSettings:

    def __init__(self):
        self.song = 0            # index into Music.SONGS
        self.volume = 0.5        # 0.0 .. 1.0
        self.language = 0        # index into Language.LANGUAGES

        # Each player has a colour and a head accessory (indexes into Appearance lists)
        self.p1_color = 0
        self.p1_accessory = 0
        self.p2_color = 1
        self.p2_accessory = 2

    def player_color(self, player):
        index = self.p1_color if player == 1 else self.p2_color
        return COLORS[index][1]

    def player_accessory(self, player):
        index = self.p1_accessory if player == 1 else self.p2_accessory
        return ACCESSORIES[index]
