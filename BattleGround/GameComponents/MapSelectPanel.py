
# ==========================================
# MAPSELECTPANEL.PY
# Screen shown after clicking START: the players pick one of 3 maps.
#
# Each map has a "card" with a small top-down preview of the arena
# (floor, walls, crates, barriers and spawn pads), its name and a
# short description. The obstacles in the preview are drawn with
# glTranslatef + glRotatef, the same transformations as in 3D.
#
# ==========================================

import pygame
from OpenGL.GL import *

from GameComponents.UI import (
    UIDrawer, ORANGE, LIGHT_ORANGE, PANEL_COLOR,
    TEXT_ORANGE, TEXT_WHITE, TEXT_GREY
)
from GameComponents.Maps import MAPS


class MapSelectPanel:

    def __init__(self, screen_width=1280, screen_height=720):

        self.screen_width = screen_width
        self.screen_height = screen_height

        self.ui = UIDrawer()

        # Panel position and size
        self.panel_x = 90
        self.panel_y = 90
        self.panel_width = 1100
        self.panel_height = 540

        # Three cards side by side: (x, y, width, height)
        self.card_width = 320
        self.card_height = 330
        gap = 35
        first_x = (screen_width - 3 * self.card_width - 2 * gap) / 2

        self.cards = {}
        for number in (1, 2, 3):
            x = first_x + (number - 1) * (self.card_width + gap)
            self.cards[number] = (x, 200, self.card_width, self.card_height)

        # Build each map's obstacles once, only for the previews
        self.preview_obstacles = {}
        for number, game_map in MAPS.items():
            self.preview_obstacles[number] = game_map["obstacles"]()

        # Back button
        self.back_button = (540, 110, 200, 56)


    # ======================================
    # DRAW THE SMALL TOP-DOWN PREVIEW OF ONE MAP
    # (x, y) = bottom-left corner of the preview in pixels
    # scale  = pixels per arena unit
    # ======================================

    def draw_preview(self, number, x, y, scale):

        game_map = MAPS[number]

        arena_w = 20
        arena_d = 14

        glPushMatrix()

        # Put the arena center (0, 0) in the middle of the preview,
        # and make 1 arena unit = "scale" pixels
        glTranslatef(x + arena_w * scale / 2, y + arena_d * scale / 2, 0)
        glScalef(scale, scale, 1)

        # Walls (a slightly bigger rectangle under the floor)
        self.ui.draw_rectangle(-10.4, -7.4, 20.8, 14.8, game_map["wall_color"])

        # Floor
        self.ui.draw_rectangle(-10, -7, 20, 14, game_map["floor_color"])

        # Spawn pads
        self.ui.draw_rectangle(-9.3, -1.3, 2.6, 2.6, (0.20, 0.45, 0.95), 0.8)
        self.ui.draw_rectangle(6.7, -1.3, 2.6, 2.6, (0.90, 0.20, 0.15), 0.8)

        # Obstacles: move to each one, turn it, draw its footprint
        for obstacle in self.preview_obstacles[number]:

            half_w, half_d = obstacle.footprint()

            if hasattr(obstacle, "size"):
                color = (0.42, 0.48, 0.54)    # crate: steel
            else:
                color = (0.80, 0.79, 0.74)    # barrier: concrete

            glPushMatrix()
            glTranslatef(obstacle.x, obstacle.y, 0)
            glRotatef(obstacle.angle, 0, 0, 1)

            self.ui.draw_rectangle(-half_w, -half_d, half_w * 2, half_d * 2, color)

            glPopMatrix()

        glPopMatrix()


    # ======================================
    # DRAW ONE MAP CARD
    # ======================================

    def draw_card(self, number, hovered):

        x, y, w, h = self.cards[number]
        game_map = MAPS[number]

        # Glow behind the hovered card
        if hovered:
            self.ui.draw_rectangle(x - 8, y - 8, w + 16, h + 16, ORANGE, 0.30)

        # Card body and border
        self.ui.draw_rectangle(x, y, w, h, PANEL_COLOR, 0.95)

        if hovered:
            self.ui.draw_outline(x, y, w, h, LIGHT_ORANGE, 4)
        else:
            self.ui.draw_outline(x, y, w, h, ORANGE, 2)

        # Map number in the top-left corner
        self.ui.draw_text(str(number), x + 16, y + h - 42, 30, TEXT_ORANGE)

        # Preview (20 x 14 units at 14 pixels per unit = 280 x 196)
        scale = 14
        preview_x = x + (w - 20 * scale) / 2
        preview_y = y + 95
        self.draw_preview(number, preview_x, preview_y, scale)

        # Name and description
        self.ui.draw_text(game_map["name"], x + w / 2, y + 60, 26,
                          TEXT_WHITE, align="center", valign="center")
        self.ui.draw_text(game_map["description"], x + w / 2, y + 28, 16,
                          TEXT_GREY, align="center", valign="center")


    # ======================================
    # DRAW THE WHOLE SCREEN
    # ======================================

    def draw(self):

        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        mouse_x, mouse_y = pygame.mouse.get_pos()
        mouse_y = self.screen_height - mouse_y

        self.ui.draw_panel(
            self.panel_x, self.panel_y,
            self.panel_width, self.panel_height
        )

        self.ui.draw_text("CHOOSE A MAP", self.screen_width / 2, 585, 42,
                          TEXT_ORANGE, align="center", valign="center")

        for number in (1, 2, 3):
            hovered = self.ui.point_inside(mouse_x, mouse_y, self.cards[number])
            self.draw_card(number, hovered)

        self.ui.draw_button(
            *self.back_button, "BACK",
            hovered=self.ui.point_inside(mouse_x, mouse_y, self.back_button),
            text_size=26
        )

        glDisable(GL_BLEND)


    # ======================================
    # HANDLE INPUT
    # Returns 1, 2 or 3 when a map is clicked,
    # "BACK" for Back / ESC, otherwise None
    # ======================================

    def handle_event(self, event):

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return "BACK"

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

            mouse_x, mouse_y = event.pos
            mouse_y = self.screen_height - mouse_y

            for number, card in self.cards.items():
                if self.ui.point_inside(mouse_x, mouse_y, card):
                    return number

            if self.ui.point_inside(mouse_x, mouse_y, self.back_button):
                return "BACK"

        return None
