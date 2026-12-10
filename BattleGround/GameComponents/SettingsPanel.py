
# ==========================================
# SETTINGSPANEL.PY
# Settings screen with only three things:
#   1. Music selection (Song 1 / Song 2)
#   2. Music volume slider
#   3. Back button
#
# Music: pygame.mixer. Drawing: OpenGL, in the shared UI style.
#
# ==========================================

import pygame
from OpenGL.GL import *
from pathlib import Path

from GameComponents.UI import (
    UIDrawer, ORANGE, ORANGE_DARK, TEXT_ORANGE, TEXT_WHITE, TEXT_GREY
)


class SettingsPanel:

    def __init__(self, screen_width=1280, screen_height=720):

        self.screen_width = screen_width
        self.screen_height = screen_height

        self.ui = UIDrawer()

        # Locate music folder
        project_folder = Path(__file__).resolve().parent.parent
        self.music_folder = project_folder / "Assets" / "music"

        # Music files
        self.songs = {
            "SONG 1": self.music_folder / "song1.mp3",
            "SONG 2": self.music_folder / "song2.mp3"
        }

        # Current settings
        self.selected_song = "SONG 1"
        self.music_volume = 0.5

        # Panel position and size
        self.panel_x = 340
        self.panel_y = 130
        self.panel_width = 600
        self.panel_height = 460

        # Song buttons side by side: (x, y, width, height)
        self.song1_button = (400, 400, 230, 58)
        self.song2_button = (650, 400, 230, 58)

        # Volume slider
        self.slider_x = 420
        self.slider_y = 290
        self.slider_width = 360
        self.slider_height = 14

        # Back button
        self.back_button = (540, 160, 200, 58)

        self.dragging_slider = False

        # Start first song
        self.play_song("SONG 1")


    # ======================================
    # PLAY SELECTED SONG
    # ======================================

    def play_song(self, song_name):

        song_path = self.songs[song_name]

        if not song_path.exists():
            raise FileNotFoundError(
                f"Music file not found: {song_path}"
            )

        pygame.mixer.music.load(str(song_path))
        pygame.mixer.music.set_volume(self.music_volume)
        pygame.mixer.music.play(-1)

        self.selected_song = song_name


    # ======================================
    # DRAW SETTINGS PANEL
    # ======================================

    def draw(self):

        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        # Mouse position (y from the bottom) for hover effects
        mouse_x, mouse_y = pygame.mouse.get_pos()
        mouse_y = self.screen_height - mouse_y

        center_x = self.panel_x + self.panel_width / 2

        # Panel (same look as the game-over panel)
        self.ui.draw_panel(
            self.panel_x, self.panel_y,
            self.panel_width, self.panel_height
        )

        # Title
        self.ui.draw_text("SETTINGS", center_x, 540, 42, TEXT_ORANGE,
                          align="center", valign="center")

        # ---------- Music selection ----------
        self.ui.draw_text("MUSIC", center_x, 485, 22, TEXT_GREY,
                          align="center", valign="center")

        for name, rectangle in (("SONG 1", self.song1_button),
                                ("SONG 2", self.song2_button)):

            is_selected = (self.selected_song == name)

            # The selected song is always orange; others glow on hover
            self.ui.draw_button(
                *rectangle, name,
                hovered=self.ui.point_inside(mouse_x, mouse_y, rectangle)
                and not is_selected,
                selected=is_selected,
                text_size=24
            )

            # Small label under the song that is playing
            if is_selected:
                x, y, width, height = rectangle
                self.ui.draw_text("NOW PLAYING", x + width / 2, y - 14, 14,
                                  TEXT_ORANGE, align="center", valign="center")

        # ---------- Volume slider ----------
        self.ui.draw_text("MUSIC VOLUME", center_x, 345, 22, TEXT_GREY,
                          align="center", valign="center")

        # Track (empty part)
        self.ui.draw_rectangle(
            self.slider_x, self.slider_y,
            self.slider_width, self.slider_height,
            (0.18, 0.19, 0.22)
        )

        # Filled part (how loud)
        self.ui.draw_rectangle(
            self.slider_x, self.slider_y,
            self.slider_width * self.music_volume, self.slider_height,
            ORANGE
        )

        self.ui.draw_outline(
            self.slider_x, self.slider_y,
            self.slider_width, self.slider_height,
            ORANGE_DARK
        )

        # Knob
        knob_x = self.slider_x + self.slider_width * self.music_volume
        self.ui.draw_button(knob_x - 11, self.slider_y - 11, 22, 36, "",
                            selected=True)

        # Percentage
        percentage = int(self.music_volume * 100)
        self.ui.draw_text(f"{percentage}%", self.slider_x + self.slider_width + 25,
                          self.slider_y + 7, 22, TEXT_WHITE, valign="center")

        # ---------- Back button ----------
        self.ui.draw_button(
            *self.back_button, "BACK",
            hovered=self.ui.point_inside(mouse_x, mouse_y, self.back_button),
            text_size=26
        )

        glDisable(GL_BLEND)


    # ======================================
    # HANDLE MOUSE INPUT
    # Returns "BACK" when the player wants to leave this screen
    # ======================================

    def handle_event(self, event):

        # ESC also goes back
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.dragging_slider = False
            return "BACK"

        # Mouse button pressed
        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                mouse_x, mouse_y = event.pos
                mouse_y = self.screen_height - mouse_y

                # Song 1 selected
                if self.point_inside(
                    mouse_x, mouse_y, self.song1_button
                ):
                    self.play_song("SONG 1")

                # Song 2 selected
                elif self.point_inside(
                    mouse_x, mouse_y, self.song2_button
                ):
                    self.play_song("SONG 2")

                # Volume slider clicked
                elif (
                    self.slider_x <= mouse_x
                    <= self.slider_x + self.slider_width
                    and self.slider_y - 15 <= mouse_y
                    <= self.slider_y + 25
                ):
                    self.dragging_slider = True
                    self.update_volume(mouse_x)

                # Back button clicked
                elif self.point_inside(
                    mouse_x, mouse_y, self.back_button
                ):
                    self.dragging_slider = False
                    return "BACK"

        # Mouse button released
        elif event.type == pygame.MOUSEBUTTONUP:

            if event.button == 1:
                self.dragging_slider = False

        # Slider dragged
        elif event.type == pygame.MOUSEMOTION:

            if self.dragging_slider:
                mouse_x, mouse_y = event.pos
                self.update_volume(mouse_x)

        return None


    # ======================================
    # UPDATE MUSIC VOLUME
    # ======================================

    def update_volume(self, mouse_x):

        relative_x = mouse_x - self.slider_x

        self.music_volume = max(
            0.0,
            min(1.0, relative_x / self.slider_width)
        )

        pygame.mixer.music.set_volume(self.music_volume)


    # ======================================
    # CHECK MOUSE POSITION
    # ======================================

    def point_inside(self, mouse_x, mouse_y, rectangle):

        x, y, width, height = rectangle

        return (
            x <= mouse_x <= x + width
            and y <= mouse_y <= y + height
        )
