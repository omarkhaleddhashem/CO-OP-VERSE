
# ==========================================
# SKINSELECTPANEL.PY
# Screen after the map is chosen: each player picks a tank skin.
#
# Each player has a box with a ROTATING 3D TANK wearing the skin.
# The 3D tank is drawn in its own small viewport (glViewport):
# OpenGL draws into just that rectangle of the window, with its
# own perspective camera, on top of the 2D panel.
#
# Change skin: click the < > arrows, or
#   Player 1: A / D        Player 2: LEFT / RIGHT
#
# ==========================================

import math
import pygame
from OpenGL.GL import *
from OpenGL.GLU import *

from GameComponents.UI import (
    UIDrawer, ORANGE, TEXT_ORANGE, TEXT_WHITE, TEXT_GREY, TEXT_BLUE, TEXT_RED
)
from GameComponents.Skins import SKINS
from GameComponents.Tank import Tank


class SkinSelectPanel:

    def __init__(self, screen_width, screen_height, skin_textures,
                 player1_color, player2_color):

        self.screen_width = screen_width
        self.screen_height = screen_height

        self.ui = UIDrawer()
        self.skin_textures = skin_textures

        # Index into SKINS chosen by each player
        self.choice = {1: 0, 2: 0}

        # Panel
        self.panel_x = 90
        self.panel_y = 70
        self.panel_width = 1100
        self.panel_height = 580

        # Preview boxes (x, y, width, height), one per player
        self.preview_boxes = {
            1: (150, 240, 460, 290),
            2: (670, 240, 460, 290),
        }

        # Arrow buttons under each preview
        self.arrow_buttons = {}
        for player, (x, y, w, h) in self.preview_boxes.items():
            self.arrow_buttons[(player, -1)] = (x, y - 70, 60, 52)            # <
            self.arrow_buttons[(player, 1)] = (x + w - 60, y - 70, 60, 52)    # >

        # Bottom buttons
        self.back_button = (380, 90, 220, 58)
        self.start_button = (680, 90, 260, 58)

        # Two preview tanks standing at the origin; they spin slowly
        self.preview_tanks = {
            1: Tank(0, 0, 30, player1_color, {}),
            2: Tank(0, 0, 150, player2_color, {}),
        }

        self.player_info = {
            1: ("PLAYER 1", TEXT_BLUE, "A / D"),
            2: ("PLAYER 2", TEXT_RED, "LEFT / RIGHT"),
        }


    # ======================================
    # CHANGE A PLAYER'S SKIN (step = -1 or +1, wraps around)
    # ======================================

    def change_skin(self, player, step):

        self.choice[player] = (self.choice[player] + step) % len(SKINS)


    # ======================================
    # TEXTURE CHOSEN BY A PLAYER (used when the battle starts)
    # ======================================

    def get_skin_texture(self, player):

        return self.skin_textures[self.choice[player]]


    # ======================================
    # DRAW ONE ROTATING 3D TANK INSIDE ITS PREVIEW BOX
    # ======================================

    def draw_tank_preview(self, player):

        x, y, w, h = self.preview_boxes[player]
        tank = self.preview_tanks[player]

        tank.skin_texture = self.get_skin_texture(player)
        tank.angle = (tank.angle + 0.8) % 360        # spin animation

        # Draw only inside the preview box
        glViewport(int(x), int(y), int(w), int(h))
        glEnable(GL_DEPTH_TEST)

        # Own camera for this little window (saved and restored after)
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        gluPerspective(35, w / h, 0.5, 50)

        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        gluLookAt(0, -3.6, 2.2,    0, 0, 0.35,    0, 0, 1)

        # A simple round platform under the tank
        glColor3f(0.20, 0.21, 0.24)
        glBegin(GL_POLYGON)
        for i in range(32):
            a = 2 * math.pi * i / 32
            glVertex3f(1.5 * math.cos(a), 1.5 * math.sin(a), -0.01)
        glEnd()

        # Draw the tank bigger than in the game so the skin is easy to see
        glPushMatrix()
        glScalef(1.3, 1.3, 1.3)
        tank.draw()
        glPopMatrix()

        # Restore everything for the 2D screen
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)

        glDisable(GL_DEPTH_TEST)
        glViewport(0, 0, self.screen_width, self.screen_height)


    # ======================================
    # DRAW THE WHOLE SCREEN
    # ======================================

    def draw(self):

        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        mouse_x, mouse_y = pygame.mouse.get_pos()
        mouse_y = self.screen_height - mouse_y

        self.ui.draw_panel(self.panel_x, self.panel_y,
                           self.panel_width, self.panel_height)

        self.ui.draw_text("CHOOSE YOUR SKIN", self.screen_width / 2, 610, 40,
                          TEXT_ORANGE, align="center", valign="center")

        for player in (1, 2):

            x, y, w, h = self.preview_boxes[player]
            name, text_color, keys = self.player_info[player]

            # Player name above the box
            self.ui.draw_text(name, x + w / 2, y + h + 22, 26, text_color,
                              align="center", valign="center")

            # Dark preview box with a border
            self.ui.draw_rectangle(x, y, w, h, (0.04, 0.05, 0.06), 0.95)
            self.ui.draw_outline(x, y, w, h, ORANGE, 2)

            # Arrows and skin name
            for step, label in ((-1, "<"), (1, ">")):
                rect = self.arrow_buttons[(player, step)]
                self.ui.draw_button(*rect, label,
                                    hovered=self.ui.point_inside(mouse_x, mouse_y, rect),
                                    text_size=28)

            skin_name = SKINS[self.choice[player]][0]
            self.ui.draw_text(skin_name, x + w / 2, y - 36, 24, TEXT_WHITE,
                              align="center", valign="center")
            self.ui.draw_text(keys, x + w / 2, y - 62, 14, TEXT_GREY,
                              align="center", valign="center")

        # Bottom buttons
        self.ui.draw_button(*self.back_button, "BACK",
                            hovered=self.ui.point_inside(mouse_x, mouse_y, self.back_button),
                            text_size=26)
        self.ui.draw_button(*self.start_button, "START BATTLE",
                            hovered=self.ui.point_inside(mouse_x, mouse_y, self.start_button),
                            text_size=26)

        glDisable(GL_BLEND)

        # 3D tanks last, on top of their dark boxes
        self.draw_tank_preview(1)
        self.draw_tank_preview(2)


    # ======================================
    # HANDLE INPUT
    # Returns "START", "BACK" or None
    # ======================================

    def handle_event(self, event):

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                return "BACK"

            # Keyboard skin change
            if event.key == pygame.K_a:
                self.change_skin(1, -1)
            elif event.key == pygame.K_d:
                self.change_skin(1, 1)
            elif event.key == pygame.K_LEFT:
                self.change_skin(2, -1)
            elif event.key == pygame.K_RIGHT:
                self.change_skin(2, 1)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

            mouse_x, mouse_y = event.pos
            mouse_y = self.screen_height - mouse_y

            for (player, step), rect in self.arrow_buttons.items():
                if self.ui.point_inside(mouse_x, mouse_y, rect):
                    self.change_skin(player, step)

            if self.ui.point_inside(mouse_x, mouse_y, self.start_button):
                return "START"

            if self.ui.point_inside(mouse_x, mouse_y, self.back_button):
                return "BACK"

        return None
