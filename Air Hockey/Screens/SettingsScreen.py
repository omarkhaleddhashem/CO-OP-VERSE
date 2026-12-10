# ==========================================
# SETTINGSSCREEN.PY
# Change the song, the volume, the language,
# and each player's mallet colour and look. A preview of both
# mallets at the bottom shows the change right away.
# ==========================================

import pygame
from OpenGL.GLUT import GLUT_BITMAP_HELVETICA_18

from GameComponents.Drawing import draw_rect, draw_rect_outline, draw_text, draw_text_centered, \
    draw_big_text_centered, draw_textured_rect
from GameComponents.Mallet import Mallet
from GameComponents.Appearance import COLORS, STYLES
from GameComponents.Language import LANGUAGES, text
from GameComponents.Music import SONGS

ROWS = ["song", "volume", "language", "p1_color", "p1_style", "p2_color", "p2_style"]
CYAN = (0.3, 0.9, 1.0)


class SettingsScreen:

    def __init__(self, settings, background, music):
        self.settings = settings
        self.background = background
        self.music = music
        self.selected = 0
        self.preview1 = Mallet(1, (1, 1, 1), "classic")
        self.preview2 = Mallet(2, (1, 1, 1), "classic")
        self.preview1.x, self.preview1.y = 330, 90
        self.preview2.x, self.preview2.y = 470, 90

    # ======================================
    # INPUT
    # ======================================

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return None
        if event.key in (pygame.K_ESCAPE, pygame.K_RETURN):
            return "MENU"
        if event.key == pygame.K_UP:
            self.selected = (self.selected - 1) % len(ROWS)
        elif event.key == pygame.K_DOWN:
            self.selected = (self.selected + 1) % len(ROWS)
        elif event.key == pygame.K_LEFT:
            self.change(ROWS[self.selected], -1)
        elif event.key == pygame.K_RIGHT:
            self.change(ROWS[self.selected], +1)
        return None

    def change(self, row, step):
        s = self.settings
        if row == "song":
            s.song = (s.song + step) % len(SONGS)
            self.music.play(s.song, s.volume)          # hear the new song now
        elif row == "volume":
            s.volume = round(min(1.0, max(0.0, s.volume + step * 0.1)), 1)
            self.music.set_volume(s.volume)
            self.music.effect("hit")                   # hear how loud the effects are
        elif row == "language":
            s.language = (s.language + step) % len(LANGUAGES)
        elif row == "p1_color":
            s.p1_color = (s.p1_color + step) % len(COLORS)
        elif row == "p1_style":
            s.p1_style = (s.p1_style + step) % len(STYLES)
        elif row == "p2_color":
            s.p2_color = (s.p2_color + step) % len(COLORS)
        elif row == "p2_style":
            s.p2_style = (s.p2_style + step) % len(STYLES)

    def value_text(self, row):
        # What to write on the right side of each row
        s = self.settings
        if row == "song":
            return SONGS[s.song][0]
        if row == "volume":
            return f"{int(s.volume * 100)}%"
        if row == "language":
            return LANGUAGES[s.language]
        if row == "p1_color":
            return text(s, COLORS[s.p1_color][0])
        if row == "p1_style":
            return text(s, STYLES[s.p1_style])
        if row == "p2_color":
            return text(s, COLORS[s.p2_color][0])
        return text(s, STYLES[s.p2_style])

    # ======================================
    # UPDATE + DRAW
    # ======================================

    def update(self):
        for number, mallet in ((1, self.preview1), (2, self.preview2)):
            mallet.color = self.settings.player_color(number)
            mallet.style = self.settings.player_style(number)
            mallet.spin += 3
        return None

    def draw(self):
        draw_textured_rect(self.background, 0, 0, 800, 600, brightness=0.45)
        draw_big_text_centered(400, 530, text(self.settings, "settings").upper(), CYAN, 0.3, 4)

        for i, row in enumerate(ROWS):
            y = 470 - i * 46
            selected = (i == self.selected)
            draw_rect(150, y - 12, 500, 38, (0.1, 0.25, 0.3) if selected else (0.08, 0.07, 0.16))
            if selected:
                draw_rect_outline(150, y - 12, 500, 38, CYAN)
            draw_text(170, y, text(self.settings, row), (1, 1, 1))

            # "<  value  >" on the right side
            arrow_color = CYAN if selected else (0.5, 0.5, 0.5)
            draw_text(430, y, "<", arrow_color)
            draw_text_centered(530, y, self.value_text(row), CYAN if selected else (0.9, 0.9, 0.9))
            draw_text(620, y, ">", arrow_color)

            if row == "volume":   # a small bar under the number
                draw_rect(460, y - 8, 140, 4, (0.3, 0.3, 0.3))
                draw_rect(460, y - 8, 140 * self.settings.volume, 4, CYAN)

        draw_text_centered(400, 140, text(self.settings, "settings_hint"), (0.8, 0.8, 0.8),
                           GLUT_BITMAP_HELVETICA_18)
        self.preview1.draw()
        self.preview2.draw()
        draw_text_centered(400, 12, text(self.settings, "back_hint"), (0.8, 0.8, 0.8))
