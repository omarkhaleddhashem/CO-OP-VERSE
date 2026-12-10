"""
Chicken Invaders - simple 2-player co-op game (Python + OpenGL via pygame)

Install:  pip install pygame PyOpenGL
Run:      python main.py   (from inside the chicken_invaders folder)
"""
import pygame
from pygame.locals import DOUBLEBUF, OPENGL, QUIT, KEYDOWN, MOUSEMOTION, MOUSEBUTTONDOWN
from OpenGL.GL import *

from constants import W, H, RATE
from settings import load_settings, save_settings


def main():
    pygame.mixer.pre_init(RATE, -16, 1, 512)
    pygame.init()
    pygame.display.set_mode((W, H), DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Chicken Invaders")

    glViewport(0, 0, W, H)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0, W, H, 0, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    load_settings()

    from app import App  # imported after pygame/OpenGL are initialised
    app = App()
    clock = pygame.time.Clock()

    while True:
        dt = min(clock.tick(60) / 1000, 0.05)
        for e in pygame.event.get():
            if e.type == QUIT:
                save_settings()
                pygame.quit()
                return
            if e.type == KEYDOWN:
                app.key(e.key)
            if e.type == MOUSEMOTION:
                app.mouse(e.pos, False)
            if e.type == MOUSEBUTTONDOWN and e.button == 1:
                app.mouse(e.pos, True)
        app.update(dt, pygame.key.get_pressed())
        app.draw(dt)
        pygame.display.flip()


if __name__ == "__main__":
    main()
