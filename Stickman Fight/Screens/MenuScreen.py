# ==========================================
# MENUSCREEN.PY
# Home screen: New Game, How to Play, Settings, Exit.
# Works with the keyboard (UP / DOWN / ENTER) and the mouse.
# ==========================================

import pygame
from OpenGL.GLUT import GLUT_BITMAP_HELVETICA_18, GLUT_BITMAP_TIMES_ROMAN_24

from GameComponents.Drawing import draw_rect, draw_rect_outline, draw_text_centered, \
    draw_big_text_centered, draw_textured_rect
from GameComponents.Stickman import Stickman
from GameComponents.Language import text

# (word key, screen to open)
BUTTONS = [
    ("new_game",    "FIGHT"),
    ("how_to_play", "HOW_TO_PLAY"),
    ("settings",    "SETTINGS"),
    ("exit",        "EXIT"),
]
BUTTON_X, BUTTON_W, BUTTON_H = 280, 240, 50
FIRST_BUTTON_Y = 330      # top button; the next ones go down by 70


class MenuScreen:

    def __init__(self, settings, background):
        self.settings = settings
        self.background = background       # texture id
        self.selected = 0
        # Two stickmen standing on either side of the buttons
        self.fighter1 = Stickman(140, 1, (1, 1, 1), "none")
        self.fighter2 = Stickman(660, -1, (1, 1, 1), "none")

    def button_y(self, index):
        return FIRST_BUTTON_Y - index * 70

    def button_at(self, mouse_x, mouse_y):
        # pygame counts y from the TOP, OpenGL from the BOTTOM -> flip it
        y = 600 - mouse_y
        for i in range(len(BUTTONS)):
            by = self.button_y(i)
            if BUTTON_X <= mouse_x <= BUTTON_X + BUTTON_W and by <= y <= by + BUTTON_H:
                return i
        return None

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected = (self.selected - 1) % len(BUTTONS)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected = (self.selected + 1) % len(BUTTONS)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                return BUTTONS[self.selected][1]
            elif event.key == pygame.K_ESCAPE:
                return "EXIT"

        if event.type == pygame.MOUSEMOTION:
            hovered = self.button_at(*event.pos)
            if hovered is not None:
                self.selected = hovered

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            clicked = self.button_at(*event.pos)
            if clicked is not None:
                return BUTTONS[clicked][1]
        return None

    def update(self):
        # Show the players' chosen looks, and let them "breathe"
        self.fighter1.color = self.settings.player_color(1)
        self.fighter1.accessory = self.settings.player_accessory(1)
        self.fighter2.color = self.settings.player_color(2)
        self.fighter2.accessory = self.settings.player_accessory(2)
        self.fighter1.update(None, None)
        self.fighter2.update(None, None)
        return None

    def draw(self):
        draw_textured_rect(self.background, 0, 0, 800, 600, brightness=0.45)
        draw_big_text_centered(400, 470, text(self.settings, "title"), (1, 0.8, 0.2), 0.42, 5)

        for i, (key, _) in enumerate(BUTTONS):
            y = self.button_y(i)
            if i == self.selected:
                draw_rect(BUTTON_X, y, BUTTON_W, BUTTON_H, (1, 0.8, 0.2))
                text_color = (0.1, 0.1, 0.1)
            else:
                draw_rect(BUTTON_X, y, BUTTON_W, BUTTON_H, (0.15, 0.15, 0.2))
                text_color = (1, 1, 1)
            draw_rect_outline(BUTTON_X, y, BUTTON_W, BUTTON_H, (1, 0.8, 0.2))
            draw_text_centered(400, y + 17, text(self.settings, key), text_color,
                               GLUT_BITMAP_TIMES_ROMAN_24)

        self.fighter1.draw()
        self.fighter2.draw()
        draw_text_centered(400, 25, text(self.settings, "menu_hint"), (0.8, 0.8, 0.8),
                           GLUT_BITMAP_HELVETICA_18)
