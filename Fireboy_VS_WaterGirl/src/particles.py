"""Background embers (fire, left side) and bubbles (water, right side), drawn as GL_POINTS."""
import math
import random
from OpenGL.GL import *  # noqa
from .config import (W, H)
from .gfx import col


def new_particle(init=False):
    kind = random.choice((0, 1))
    x = random.uniform(0, W / 2) if kind == 0 else random.uniform(W / 2, W)
    y = random.uniform(0, H) if init else H + 10
    return [x, y, random.uniform(25, 70), random.uniform(2, 6), kind, random.uniform(0, 6.28)]


def update_particles(game, dt):
    for i, p in enumerate(game.particles):
        p[1] -= p[2] * dt
        p[0] += math.sin(game.t * 1.5 + p[5]) * 12 * dt
        if p[1] < -10:
            game.particles[i] = new_particle()


def draw_particles(game):
    for x, y, _, size, kind, _ in game.particles:
        glPointSize(size)
        col((255, 150, 50) if kind == 0 else (90, 180, 255), 0.55)
        glBegin(GL_POINTS)
        glVertex2f(x, y)
        glEnd()
