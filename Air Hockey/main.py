# ==========================================
# MAIN.PY  -  AIR HOCKEY
# A 2-player air hockey game made with Pygame + PyOpenGL.
# Run with:  python main.py
#
# This file:
#   - opens the window and sets up a 2D OpenGL view in pixels
#   - creates every screen (they live in the Screens/ folder)
#   - runs the main loop: read input -> update -> draw
#
# Screens: LOADING -> MENU -> MATCH / HOW_TO_PLAY / SETTINGS
# Each screen has the same three methods:
#   handle_event(event)  -> returns the name of the next screen, or None
#   update()             -> returns the name of the next screen, or None
#   draw()
# ==========================================

import sys
import os
import pygame
from pygame.locals import DOUBLEBUF, OPENGL
from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import glutInit

from GameComponents.Drawing import load_texture
from GameComponents.GameSettings import GameSettings
from GameComponents.Music import MusicPlayer
from Screens.LoadingScreen import LoadingScreen
from Screens.MenuScreen import MenuScreen
from Screens.HowToPlayScreen import HowToPlayScreen
from Screens.SettingsScreen import SettingsScreen
from Screens.MatchScreen import MatchScreen

WIDTH, HEIGHT = 800, 600

# Run from the game folder, so "images/..." paths always work
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# ------------------------------------------
# WINDOW + OPENGL SETUP
# ------------------------------------------
pygame.init()
glutInit(sys.argv)                                   # needed for GLUT text
pygame.display.set_mode((WIDTH, HEIGHT), DOUBLEBUF | OPENGL)
pygame.display.set_caption("Air Hockey")

glClearColor(0, 0, 0, 1)
glEnable(GL_BLEND)                                   # allow see-through shapes (shadows, trail)
glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
glEnable(GL_LINE_SMOOTH)                             # smoother lines

glMatrixMode(GL_PROJECTION)
glLoadIdentity()
gluOrtho2D(0, WIDTH, 0, HEIGHT)                      # 1 unit = 1 pixel, (0,0) bottom-left
glMatrixMode(GL_MODELVIEW)

# ------------------------------------------
# GAME OBJECTS
# ------------------------------------------
settings = GameSettings()
music = MusicPlayer()
background = load_texture("images/background.png")  # menu background
table = load_texture("images/table.png")            # table surface

screens = {
    "LOADING":     LoadingScreen(settings, table),
    "MENU":        MenuScreen(settings, background),
    "HOW_TO_PLAY": HowToPlayScreen(settings, background),
    "SETTINGS":    SettingsScreen(settings, background, music),
    "MATCH":       MatchScreen(settings, table, music),
}
current = "LOADING"
music.play(settings.song, settings.volume)


def change_screen(next_screen):
    # Switch to another screen. "MATCH" always starts a fresh match.
    global current
    if next_screen == "EXIT":
        pygame.quit()
        sys.exit()
    if next_screen == "MATCH":
        screens["MATCH"].new_match()
    current = next_screen


# ------------------------------------------
# MAIN LOOP
# ------------------------------------------
clock = pygame.time.Clock()

while True:
    # 1. Input
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            change_screen("EXIT")
        next_screen = screens[current].handle_event(event)
        if next_screen:
            change_screen(next_screen)

    # 2. Update
    next_screen = screens[current].update()
    if next_screen:
        change_screen(next_screen)

    # 3. Draw
    glClear(GL_COLOR_BUFFER_BIT)
    glLoadIdentity()
    screens[current].draw()
    pygame.display.flip()
    clock.tick(60)                                   # 60 frames per second
